"""Pipeline lifecycle and single-image generation. torch/diffusers are imported lazily, off the GUI thread."""
from __future__ import annotations

import importlib.metadata
import os
import time
import types
from pathlib import Path

import logging

from . import lora as R
from . import models as M
from . import params as P
from . import img2img as I
from .preview import LinearPreview
from .vae_preview import VaePreview
from .samplers import make_scheduler
from .settings import app_home, physical_memory
from .moss_forward import mps_transformer_forward, reset_step_cache

PREVIEW_INTERVAL = 0.5   # seconds between live previews
BOTH_LOADED_FROM = 120 * 2**30     # memory from which the generation and editing models are kept loaded together
log = logging.getLogger(__name__)


class Cancelled(Exception):
    pass


def pick_device():
    import torch
    if torch.backends.mps.is_available():
        return "mps"
    return "cuda" if torch.cuda.is_available() else "cpu"


def compile_blocks(transformer, device):
    """Compile the repeated transformer blocks (where the time goes); the outer forward stays eager."""
    backend = "aot_eager" if device == "mps" else "inductor"
    for block in transformer.layers:
        block.compile(backend=backend)


def uncompile_blocks(transformer):
    for block in transformer.layers:
        block._compiled_call_impl = None


def _is_compile_error(exc):
    """Errors raised by torch.compile itself (dynamo / aot / inductor), not by the model."""
    return any(part in type(exc).__module__ for part in ("_dynamo", "_inductor", "_functorch"))


class PromptCache:
    """LRU of (embeds, mask) per (text, max_sequence_length), so repeated prompts skip the text encoder."""

    def __init__(self, size=16):
        self.size, self.items = size, {}

    def get(self, key):
        value = self.items.pop(key, None)
        if value is not None:
            self.items[key] = value
        return value

    def put(self, key, value):
        self.items.pop(key, None)
        self.items[key] = value
        while len(self.items) > self.size:
            self.items.pop(next(iter(self.items)))


def library_versions():
    names = ("torch", "diffusers", "transformers", "accelerate")
    out = {}
    for name in names:
        try:
            out[name] = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            pass
    return out


def watch_steps(scheduler, on_step_output):
    """Wrap scheduler.step to report (x̂₀ = x_t − σ v, next latent) after each solver step."""
    original = scheduler.step
    train_steps = scheduler.config.num_train_timesteps

    def step(model_output, timestep, sample, *args, **kwargs):
        out = original(model_output, timestep, sample, *args, **kwargs)
        sigma = float(timestep) / train_steps
        on_step_output(sample - sigma * model_output, out[0] if isinstance(out, tuple) else out.prev_sample)
        return out

    scheduler.step = step


def clear_preview_stats():
    """Delete the live-preview decoder statistics (fitted from generated pictures); they are rebuilt as new
    pictures are made."""
    for path in (app_home() / "preview").glob("*"):
        try:
            if path.is_file():
                path.unlink()
        except OSError:
            log.warning("Could not delete %s", path)


class ModelNotDownloaded(Exception):
    pass


class CaptionHeadMissing(Exception):
    pass


def local_snapshot(model):
    """Path of the cached snapshot of a Hub repo id, resolved from the cache alone (no request).

    Not snapshot_download(local_files_only=True): recent huggingface_hub rejects a snapshot missing any repo file,
    and diffusers downloads only the files the pipeline needs (no LICENSE, .gitattributes, …)."""
    from huggingface_hub import try_to_load_from_cache
    from huggingface_hub.constants import HF_HUB_CACHE

    index = try_to_load_from_cache(model, "model_index.json", revision=P.model_revision(model))
    if not isinstance(index, str):
        log.warning("%s has no cached model_index.json in %s.", model, HF_HUB_CACHE)
        raise ModelNotDownloaded(
            f"{model} is not downloaded. Use File → Download Model… to fetch it.")
    folder = os.path.dirname(index)
    if missing := missing_files(folder):
        log.warning("%s is incomplete; missing %s.", model, ", ".join(missing[:5]))
        raise ModelNotDownloaded(
            f"{model} is incomplete ({len(missing)} files missing). Use File → Download Model… to fetch them; "
            "files already there are kept.")
    return folder


PARTS = ("transformer", "text_encoder", "vae", "scheduler", "tokenizer")
WEIGHTS = ("transformer", "text_encoder", "vae")


def missing_files(folder):
    """Files the pipeline needs that aren't readable in a snapshot (links are followed): each part's config and
    every weight shard its index lists."""
    import json

    folder, missing = Path(folder), []
    for part in PARTS:
        configs = [p for p in (folder / part).glob("*.json") if p.exists()]
        if not configs:
            missing.append(f"{part}/*.json")
        indexes = list((folder / part).glob("*.safetensors.index.json"))
        for index in indexes:
            shards = set(json.loads(index.read_text())["weight_map"].values()) if index.exists() else ()
            missing += [f"{part}/{s}" for s in sorted(shards) if not (folder / part / s).exists()]
        if part in WEIGHTS and not indexes and not any(p.exists() for p in (folder / part).glob("*.safetensors")):
            missing.append(f"{part}/*.safetensors")
    return missing


def original_folder():
    """A downloaded original model, for the parts a library model doesn't hold (SFT first)."""
    for repo in P.MODELS.values():
        try:
            return local_snapshot(repo)
        except ModelNotDownloaded:
            continue
    raise ModelNotDownloaded("Models from your library use the text encoder and image decoder of MOSS-Image-SFT "
                             "(or -Base), which aren't downloaded. Use File → Download Model… to fetch one.")


def model_folders(model):
    """{part: folder holding it as a subfolder}, and the single transformer file if a library model has one."""
    if not M.is_library(model):
        folder = local_snapshot(model)
        return {part: folder for part in M.PARTS}, None
    info = M.find(M.library_id(model))
    if info is None:
        raise ModelNotDownloaded(f"{M.display_name(model)}: this model isn't in your library any more.")
    own = Path(info["path"])
    single = own / M.SINGLE if (own / M.SINGLE).exists() else None
    folders = {}
    for part in M.PARTS:
        if (own / part).is_dir() and not (part == "transformer" and single):
            folders[part] = str(own)
        elif part != "transformer" or single is None:
            folders[part] = original_folder()
    return folders, single


def model_cached(model):
    try:
        model_folders(model)
        return True
    except ModelNotDownloaded:
        return False


def load_local_first(model, on_stage):
    """Build the pipeline from the cached snapshot's weights and the pipeline code shipped in this package
    (moss_image.py), so no downloaded code runs and the Hub is never asked anything."""
    import torch
    import transformers
    from diffusers import AutoencoderKLFlux2

    from .moss_image import MOSSImagePipeline, MOSSImageScheduler, MOSSImageTransformer

    folders, single = model_folders(model)
    local = dict(local_files_only=True)
    if single is not None:
        transformer = load_single_transformer(single, folders["scheduler"])
    else:
        transformer = MOSSImageTransformer.from_pretrained(
            folders["transformer"], subfolder="transformer", torch_dtype=torch.bfloat16, **local).eval()
    pipe = MOSSImagePipeline(
        transformer=transformer,
        scheduler=MOSSImageScheduler.from_pretrained(folders["scheduler"], subfolder="scheduler", **local),
        text_encoder=transformers.Qwen3_5Model.from_pretrained(
            folders["text_encoder"], subfolder="text_encoder", dtype=torch.bfloat16, **local).eval(),
        tokenizer=transformers.Qwen2Tokenizer.from_pretrained(folders["tokenizer"], subfolder="tokenizer", **local),
        vae=AutoencoderKLFlux2.from_pretrained(
            folders["vae"], subfolder="vae", torch_dtype=torch.float32, **local).eval())
    folder = single or folders["transformer"]
    log.info("Loaded %s from %s; no network used.", model, folder)
    return pipe


def load_single_transformer(path, original):
    """An image model from one .safetensors file, built with an original model's transformer config and
    loaded strictly, without first filling memory with throwaway weights."""
    import torch
    from safetensors.torch import load_file

    from .moss_image import MOSSImageTransformer

    config = MOSSImageTransformer.load_config(original, subfolder="transformer", local_files_only=True)
    with torch.device("meta"):
        transformer = MOSSImageTransformer.from_config(config)
    state = {M.strip(k): v.to(torch.bfloat16) for k, v in load_file(str(path)).items()}
    state.pop("rope.bands", None)
    transformer.load_state_dict(state, strict=False, assign=True)
    missing = [n for n, p in transformer.named_parameters() if p.is_meta]
    if missing:
        raise ValueError(f"{Path(path).name} is missing {len(missing)} of the image model's weights.")
    transformer.rope.bands = transformer.rope._default_bands(torch.device("cpu"))
    return transformer.eval()


def load_edit_pipeline(model):
    """Diffusers' QwenImageEditPlusPipeline from the cached snapshot alone: its classes come from Diffusers and
    Transformers, never from the repository, and the Hub is never asked anything."""
    import torch
    from diffusers import QwenImageEditPlusPipeline

    folder = local_snapshot(model)
    pipe = QwenImageEditPlusPipeline.from_pretrained(folder, torch_dtype=torch.bfloat16, local_files_only=True)
    pipe.set_progress_bar_config(disable=True)
    log.info("Loaded %s from %s; no network used.", model, folder)
    return pipe


EDIT_PREVIEW_SHARE = 0.1      # at most this share of an edit's time goes on live previews


def edit_preview(pipe, x0, height, width):
    """The edit's current estimate of the finished picture, x̂₀ (packed latents), decoded at half size: (H/2, W/2, 3)
    uint8. Decoded as the pipeline decodes, from latents averaged 2 × 2, so it costs about a quarter of the final
    decode."""
    import torch

    latents = pipe._unpack_latents(x0, height, width, pipe.vae_scale_factor).to(pipe.vae.dtype)
    latents = torch.nn.functional.avg_pool3d(latents, (1, 2, 2))
    shape = (1, pipe.vae.config.z_dim, 1, 1, 1)
    mean = torch.tensor(pipe.vae.config.latents_mean).view(shape).to(latents)
    std = torch.tensor(pipe.vae.config.latents_std).view(shape).to(latents)
    image = pipe.vae.decode(latents * std + mean, return_dict=False)[0][:, :, 0]
    image = ((image[0].float().clamp(-1, 1) + 1) * 127.5).round().byte()
    return image.permute(1, 2, 0).cpu().numpy()


CONDITION_AREA = (512 * 512, 1024 * 1024)      # the pictures an edit reads: at least, and at most, this many pixels


def reading_area(width, height):
    """How many pixels each picture is read at: Qwen's pipeline reads every picture at about 1 megapixel, which for
    a small edit costs more than making it; matched to the output instead, between the limits above."""
    low, high = CONDITION_AREA
    return max(low, min(high, width * height))


def edit_source(path):
    """A picture to edit, upright and in RGB."""
    from PIL import Image, ImageOps
    return ImageOps.exif_transpose(Image.open(path)).convert("RGB")


class Backend:
    def __init__(self):
        self.low_memory = False          # unload the text encoder after encoding; reload on a new prompt
        self.prompts = PromptCache()
        self.text_encoder_cls = None
        self.decoders = {}
        self.exact = VaePreview()
        self.pipe = None
        self.native_scheduler = None
        self.key = None
        self.device = None
        self.loras_key = ()          # the LoRAs now on the transformer: ((sha256, strength), ...)
        self.lora_weights = {}       # path → weights read from it (CPU), so strength changes don't reread
        self.edit = None             # the editing pipeline (Qwen-Image-Edit), loaded beside or instead of self.pipe
        self.edit_key = None
        self.edit_loras_key = ()

    def room_for_both(self):
        """Keep the generation and editing models loaded together (about 30 + 58 GB) when memory allows."""
        return not self.low_memory and (physical_memory() or 0) >= BOTH_LOADED_FROM

    def ensure_loaded(self, model, compile_transformer, on_stage):
        key = (model, compile_transformer)
        if key == self.key:
            return
        log.info("Loading %s from the local Hugging Face cache (offline; local_files_only=True)…", model)
        start = time.monotonic()
        on_stage("load", 0)
        self.unload()
        if self.edit is not None and not self.room_for_both():
            self.unload_edit()
        self.device = pick_device()
        pipe = load_local_first(model, on_stage)
        if self.device == "mps":
            pipe.transformer.forward = types.MethodType(mps_transformer_forward, pipe.transformer)
        pipe = pipe.to(self.device)
        if hasattr(pipe.vae, "enable_tiling"):
            pipe.vae.enable_tiling()
        if compile_transformer:
            compile_blocks(pipe.transformer, self.device)
        self.text_encoder_cls = type(pipe.text_encoder)
        self.exact = VaePreview()
        self.prompts = PromptCache()
        self.pipe, self.native_scheduler, self.key = pipe, pipe.scheduler, key
        self.loras_key = ()
        log.info("Model ready on %s in %.1f s.", self.device, time.monotonic() - start)

    def ensure_edit_loaded(self, model, on_stage):
        if model == self.edit_key:
            return
        log.info("Loading %s from the local Hugging Face cache (offline)…", model)
        start = time.monotonic()
        on_stage("load", 0)
        self.unload_edit()
        if self.pipe is not None and not self.room_for_both():
            self.unload()
        self.device = self.device or pick_device()
        pipe = load_edit_pipeline(model).to(self.device)
        if hasattr(pipe.vae, "enable_tiling"):
            pipe.vae.enable_tiling()
        self.edit, self.edit_key, self.edit_loras_key = pipe, model, ()
        log.info("Editing model ready on %s in %.1f s.", self.device, time.monotonic() - start)

    def unload_edit(self):
        self.edit = self.edit_key = None
        self.edit_loras_key = ()
        import gc
        gc.collect()
        if self.device:
            self._empty_cache()

    def apply_loras(self, p, transformer=None, key_name="loras_key"):
        """Put the picture's LoRAs on a transformer (the generation model's unless given), or take them off, only
        if they changed."""
        chosen = R.entries(p.loras)
        key = tuple((e.get("sha256"), float(e.get("strength", 1.0))) for e in chosen)
        if key == getattr(self, key_name):
            return
        loaded = []
        for e in chosen:
            info = R.locate(e)
            if info is None:
                raise ValueError(f"The LoRA “{e.get('name')}” isn't in your LoRAs any more.")
            if info["path"] not in self.lora_weights:
                self.lora_weights[info["path"]] = R.load_weights(info["path"], info.get("alpha"),
                                                                 info.get("family", "moss"))
            loaded.append((self.lora_weights[info["path"]], float(e.get("strength", 1.0))))
        R.attach(transformer if transformer is not None else self.pipe.transformer, loaded)
        setattr(self, key_name, key)
        log.info("LoRAs: %s", ", ".join(f"{e.get('name')} × {e.get('strength')}" for e in chosen) or "none")

    def unload(self):
        self.pipe = self.native_scheduler = self.key = None
        import gc
        gc.collect()
        self._empty_cache()

    def _empty_cache(self):
        import torch
        if self.device == "mps":
            torch.mps.empty_cache()
        elif self.device == "cuda":
            torch.cuda.empty_cache()

    def _text_encoder(self):
        if self.pipe.text_encoder is None:
            import torch
            log.info("Reloading the text encoder (low-memory mode).")
            encoder = self.text_encoder_cls.from_pretrained(
                model_folders(self.key[0])[0]["text_encoder"], subfolder="text_encoder", dtype=torch.bfloat16,
                local_files_only=True)
            self.pipe.text_encoder = encoder.to(self.device)
        return self.pipe.text_encoder

    def encode(self, text, max_sequence_length):
        """(embeds, mask) for one prompt, from the cache when possible."""
        key = (text, max_sequence_length)
        cached = self.prompts.get(key)
        if cached is None:
            import torch
            self._text_encoder()
            with torch.no_grad():
                cached = self.pipe.encode_prompt(text, max_sequence_length=max_sequence_length)
            self.prompts.put(key, cached)
        return cached

    def release_text_encoder(self):
        if self.low_memory and self.pipe.text_encoder is not None:
            self.pipe.text_encoder = None
            import gc
            gc.collect()
            self._empty_cache()

    fake = False

    def forget(self):
        """Drop everything derived from past prompts and pictures: cached prompt encodings and the fitted
        live-preview decoders (in memory and on disk)."""
        self.prompts = PromptCache()
        self.decoders = {}
        clear_preview_stats()

    def has(self, what, model=None):
        """Whether 'model' (that repo id) or the 'caption' head is available locally."""
        from . import describe as D
        return model_cached(model) if what == "model" else D.head_ready()

    def downloaded(self, what):
        if what == "model":
            self.key = self.edit_key = None      # reload from the cache at the next generation

    def describe(self, model, path, thinking, on_stage, on_token, cancelled, request=None):
        """Captions {'short', 'medium', 'long'} of an image, or of `request` expanded (Enhance Prompt), from the
        pipeline's own text encoder."""
        from . import describe as D

        if not D.head_ready():
            raise CaptionHeadMissing("Captioning needs a one-time download: File → Download Captioning Model…")
        self.ensure_loaded(model, True, on_stage)
        on_stage("describe", D.MAX_TOKENS[thinking])
        try:
            return D.describe(self._text_encoder(), path, thinking, on_token, cancelled, request)
        finally:
            self.release_text_encoder()
            self._empty_cache()

    def initial_noise(self, p, noise_device):
        """Starting noise with the variation chain applied: ε ← cos(πs/2)·ε + sin(πs/2)·ε(seed_s), exactly N(0, I).

        Drawn exactly as the pipeline draws it (fp32 on the generator's device), so strength 0 reproduces
        the original image.
        """
        import math

        import torch

        shape = (1, self.pipe.transformer.config.latent_channels, p.height // 16, p.width // 16)

        def draw(seed):
            generator = torch.Generator(noise_device).manual_seed(seed)
            return torch.randn(shape, generator=generator, device=noise_device, dtype=torch.float32)

        eps = draw(p.seed)
        for seed, strength in P.variation_chain(p):
            angle = math.pi * strength / 2
            eps = math.cos(angle) * eps + math.sin(angle) * draw(seed)
        return eps.to(self.device)

    def image_latents(self, p, source, noise_device, keep=None):
        """x_σ₀ = (1 − σ₀)·z₀ + σ₀·ε at the first kept step, σ₀ read from the same schedule the run will use.
        z₀ and ε are stored in `keep` (a dict) for inpainting."""
        probe = make_scheduler(p.sampler, self.native_scheduler, p.shift, sigmas=R.schedule(p.sigmas) if p.sigmas else None)
        probe.set_timesteps(p.steps, device=self.device)
        sigma = float(probe.sigmas[I.start_index(probe.sigmas, p.init_strength)])
        z0 = I.encode(self.pipe.vae, source).to(self.device)
        eps = self.initial_noise(p, noise_device)
        if keep is not None and p.mask_image:
            keep.update(z0=z0, eps=eps)
        return (1 - sigma) * z0 + sigma * eps

    def num_layers(self):
        return self.pipe.transformer.config.num_layers

    def decoder(self, model):
        name = P.model_name(model)
        if name not in self.decoders:
            self.decoders[name] = LinearPreview(app_home() / "preview" / f"{name}.npz")
        return self.decoders[name]

    def generate_edit(self, p, on_stage, on_step, cancelled, on_preview=None):
        """Edit a picture as p's prompt instructs (Qwen-Image-Edit), with any extra pictures; returns
        (PIL.Image, app-metadata dict). Live previews decode x̂₀ at half size, within EDIT_PREVIEW_SHARE of the
        time."""
        import torch

        self.ensure_edit_loaded(p.model, on_stage)
        P.validate(p)
        R.check_entries(p.loras, M.family_of(p.model))
        self.apply_loras(p, self.edit.transformer, "edit_loras_key")
        from . import areas as A

        source = edit_source(p.init_image) if p.init_image else None    # none: a new picture from references
        marked_areas = A.loads(p.areas) if source else []
        marks = A.draw_marks(source, marked_areas) if marked_areas else None
        images = [*([source] if source else []), *(edit_source(path) for path in P.references(p)),
                  *([marks] if marks else [])]             # the marked copy last: references keep their numbers

        def step_end(pipe, i, t, tensors):
            on_step(i + 1, p.steps)
            if cancelled():
                raise Cancelled
            if i + 1 == p.steps:
                on_stage("decode", 0)
            return {}

        state = {"denoise": None, "spent": 0.0, "step": 0}

        def on_step_output(x0, _latent):
            state["step"] += 1
            now = time.monotonic()
            state["denoise"] = state["denoise"] or now
            if on_preview is None or state["step"] >= p.steps:
                return
            if not p.init_image and state["step"] < max(3, p.steps // 8):
                return                     # from references alone, the first guesses are only colour noise
            if state["spent"] > EDIT_PREVIEW_SHARE * (now - state["denoise"]):
                return
            try:
                on_preview(edit_preview(self.edit, x0, p.height, p.width), True)
            except Exception:              # a preview must never cost the edit
                log.exception("Edit preview failed; no more previews for this edit.")
                state["spent"] = float("inf")
            state["spent"] += time.monotonic() - now

        noise_device = p.noise_device if p.noise_device in ("cpu", self.device) else "cpu"
        start = time.monotonic()
        watch_steps(self.edit.scheduler, on_step_output)
        from diffusers.pipelines.qwenimage import pipeline_qwenimage_edit_plus as plus
        standard = plus.VAE_IMAGE_SIZE
        plus.VAE_IMAGE_SIZE = reading_area(p.width, p.height)
        try:
            on_stage("encode", 0)
            if cancelled():
                raise Cancelled
            on_stage("denoise", p.steps)
            image = self.edit(image=images, **P.edit_kwargs(p),
                              generator=torch.Generator(noise_device).manual_seed(p.seed),
                              callback_on_step_end=step_end).images[0]
        finally:
            plus.VAE_IMAGE_SIZE = standard
            self.edit.scheduler.__dict__.pop("step", None)       # take the watcher off again
            self._empty_cache()
        meta = dict(elapsed_seconds=round(time.monotonic() - start, 2), device=self.device,
                    versions=library_versions())
        if marks is not None:
            meta["images"] = {"marks.png": marks}                # what the model was shown as picture 2
        paste = marked_areas + A.margin_areas(P.added_margins(p))
        if p.keep_rest and paste:
            meta.setdefault("images", {})
            pasted, shift = A.keep_rest(source, image, paste)
            if shift is not None:
                meta["images"]["edited.png"] = image             # the whole edit, before pasting
                meta["pasted_shift"] = list(shift)
                image = pasted
            else:
                log.warning("Not pasting the areas back: the edit isn't the original's shape.")
        return image, meta

    def generate(self, p, on_stage, on_step, cancelled, on_preview=None):
        """Run one image; returns (PIL.Image, app-metadata dict). on_preview receives (H, W, 3) uint8."""
        import numpy as np
        import torch
        from PIL import Image

        if P.is_edit(p):
            return self.generate_edit(p, on_stage, on_step, cancelled, on_preview)

        self.ensure_loaded(p.model, p.compile_transformer, on_stage)
        P.validate(p, self.num_layers())
        R.check_entries(p.loras, M.family_of(p.model))
        self.apply_loras(p)
        inpaint = {}                     # z0, eps, cells (torch) and the pixel mask, when a mask is given

        def fresh_scheduler():
            scheduler = make_scheduler(p.sampler, self.native_scheduler, p.shift, p.sde_eta, p.seed,
                                       R.schedule(p.sigmas) if p.sigmas else None)
            if p.init_image:
                I.truncate_schedule(scheduler, p.init_strength)
            if inpaint:
                I.keep_known(scheduler, inpaint["z0"], inpaint["eps"], inpaint["cells"])
            watch_steps(scheduler, on_step_output)
            return scheduler

        reset_step_cache(self.pipe.transformer)
        decoder = self.decoder(p.model)
        state = {"final": None, "shown": 0.0, "step": 0, "total": 0, "denoise_start": None, "exact_spent": 0.0,
                 "exact_shown": False}

        def on_step_output(x0, latent):
            if inpaint:
                x0 = inpaint["cells"] * x0 + (1 - inpaint["cells"]) * inpaint["z0"]
            state["final"] = latent
            state["step"] += 1
            if on_preview is None:
                return
            try:
                show_preview(x0)
            except Exception:  # a preview must never cost the image
                log.exception("Preview failed; exact previews off for this session.")
                self.exact.verified = False

        def show_preview(x0):
            now = time.monotonic()
            per_step = (now - state["denoise_start"]) / state["step"] if state["denoise_start"] else 0.0
            nothing_shown = not state["exact_shown"] and not decoder.ready
            if self.exact.due(state["step"], state["total"], state["exact_spent"], per_step, nothing_shown):
                on_preview(self.exact.decode(self.pipe.vae, x0), True)
                state["exact_spent"] += self.exact.cost
                state["exact_shown"] = True
            elif not state["exact_shown"] and decoder.ready and now - state["shown"] >= PREVIEW_INTERVAL:
                state["shown"] = now
                on_preview(decoder.decode(x0[0].float().cpu().numpy()), False)

        noise_device = p.noise_device if p.noise_device in ("cpu", self.device) else "cpu"
        generator = torch.Generator(noise_device).manual_seed(p.seed)
        original = self.pipe.progress_bar

        def progress(items):
            items = list(items)
            state["total"], state["denoise_start"] = len(items), time.monotonic()
            on_stage("denoise", len(items))
            for i, t in enumerate(items):
                if cancelled():
                    raise Cancelled
                yield t
                on_step(i + 1, len(items))
            if cancelled():
                raise Cancelled
            on_stage("decode", 0)

        start = time.monotonic()
        self.pipe.progress_bar = progress
        restore_decode = self.exact.watch_decode(self.pipe.vae)
        try:
            on_stage("encode", 0)
            kwargs = P.pipeline_kwargs(p)
            embeds, mask = self.encode(kwargs.pop("prompt"), p.max_sequence_length)
            negative = kwargs.pop("negative_prompt")
            kwargs.update(prompt_embeds=embeds, prompt_attention_mask=mask)
            if p.cfg != 1.0:
                neg_embeds, neg_mask = self.encode(negative, p.max_sequence_length)
                kwargs.update(negative_prompt_embeds=neg_embeds, negative_prompt_attention_mask=neg_mask)
            self.release_text_encoder()
            source = None
            if p.init_image:
                on_stage("encode_image", 0)
                source = I.cover(Image.open(p.init_image), p.width, p.height)
                kwargs["latents"] = self.image_latents(p, source, noise_device, inpaint)
                if p.mask_image:
                    inpaint["pixels"] = I.mask_array(p.mask_image, p.width, p.height)
                    inpaint["cells"] = torch.from_numpy(I.latent_mask(inpaint["pixels"]))[None, None].to(self.device)
            elif P.variation_chain(p):
                kwargs["latents"] = self.initial_noise(p, noise_device)
            self.pipe.scheduler = fresh_scheduler()
            try:
                image = self.pipe(**kwargs, generator=generator).images[0]
            except Exception as exc:
                if not (p.compile_transformer and _is_compile_error(exc)):
                    raise
                log.warning("Compilation failed (%s); continuing uncompiled.", exc)
                uncompile_blocks(self.pipe.transformer)
                reset_step_cache(self.pipe.transformer)
                state.update(step=0, exact_spent=0.0, exact_shown=False)
                self.pipe.scheduler = fresh_scheduler()
                image = self.pipe(**kwargs, generator=torch.Generator(noise_device).manual_seed(p.seed)).images[0]
            if "pixels" in inpaint:
                image = I.composite(image.convert("RGB"), source, inpaint["pixels"])
            self.exact.check(self.pipe.vae, state["final"])
            if state["final"] is not None:
                decoder.add(state["final"][0].float().cpu().numpy(), np.asarray(image.convert("RGB")))
        finally:
            restore_decode()
            self.pipe.progress_bar = original
            reset_step_cache(self.pipe.transformer)
            self._empty_cache()
        return image, dict(elapsed_seconds=round(time.monotonic() - start, 2), device=self.device,
                           versions=library_versions())


class FakeBackend:
    """Draws seeded noise with simulated progress; for UI work without loading the model."""

    fake = True

    def __init__(self, step_seconds=0.02, first_run=False):
        self.step_seconds = step_seconds
        self.missing = {"model", "caption"} if first_run else set()

    def forget(self):
        clear_preview_stats()

    def has(self, what, model=None):
        return what not in self.missing

    def downloaded(self, what):
        self.missing.discard(what)

    def describe(self, model, path, thinking, on_stage, on_token, cancelled, request=None):
        from PIL import Image

        if "caption" in self.missing:
            raise CaptionHeadMissing("Captioning needs a one-time download: File → Download Captioning Model…")
        if request is not None:
            size = "imagined"
        else:
            with Image.open(path) as image:
                size = f"{image.width}×{image.height}"
        on_stage("describe", 60)
        for k in range(1, 61):
            if cancelled():
                raise Cancelled
            time.sleep(self.step_seconds)
            on_token(k, 60)
        return {"short": f"A placeholder description of a {size} image.",
                "medium": f"A placeholder one-paragraph description of a {size} image, written by the fake "
                          "backend so the interface can be tried without the model.",
                "long": f"A placeholder long description of a {size} image. The real one describes the "
                        "composition, subjects, setting, colors, lighting, style and any visible text."}

    def generate(self, p, on_stage, on_step, cancelled, on_preview=None):
        import numpy as np
        from PIL import Image

        P.validate(p, 42)
        if "model" in self.missing:
            raise ModelNotDownloaded(f"{p.model} is not downloaded. Use File → Download Model… to fetch it.")
        on_stage("encode", 0)
        rng = np.random.default_rng(p.seed)
        y, x = np.mgrid[0:p.height, 0:p.width]
        base = rng.uniform(0, 255, 3)
        final = np.clip(base + 80 * np.sin(x[..., None] / (20 + 40 * rng.random(3)))
                        + 80 * np.cos(y[..., None] / (20 + 40 * rng.random(3))), 0, 255)
        for seed, strength in P.variation_chain(p):
            other = np.random.default_rng(seed).uniform(0, 255, final.shape)
            final = (1 - strength) * final + strength * other
        if p.init_image:
            source = np.asarray(I.cover(Image.open(p.init_image), p.width, p.height), dtype=np.float64)
            final = (1 - p.init_strength) * source + p.init_strength * final
            if p.mask_image:
                m = I.mask_array(p.mask_image, p.width, p.height)[..., None]
                final = m * final + (1 - m) * source
        noise = rng.uniform(0, 255, final.shape)
        on_stage("denoise", p.steps)
        for i in range(p.steps):
            if cancelled():
                raise Cancelled
            time.sleep(self.step_seconds)
            if on_preview is not None:
                t = (i + 1) / p.steps
                on_preview(((1 - t) * noise + t * final).astype("uint8"), t > 0.5)
            on_step(i + 1, p.steps)
        on_stage("decode", 0)
        return Image.fromarray(final.astype("uint8")), dict(elapsed_seconds=0.0, device="fake")
