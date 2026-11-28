import json
from dataclasses import replace

import pytest
from PIL import Image

from blokjutsu import lora as R
from blokjutsu import models as M
from blokjutsu import params as P


@pytest.fixture
def pictures(tmp_path):
    paths = []
    for name in ("cat.png", "hat.png", "park.png"):
        Image.new("RGB", (64, 48), (120, 80, 40)).save(tmp_path / name)
        paths.append(str(tmp_path / name))
    return paths


def edit(pictures, **changes):
    return replace(P.Params(prompt="put the hat from picture 2 on the cat", model=P.DEFAULT_EDIT_MODEL,
                            init_image=pictures[0], references=json.dumps(pictures[1:2])), **changes)


def test_edit_model_family():
    assert M.family_of(P.DEFAULT_EDIT_MODEL) == "qwen-image" and M.family_of(P.DEFAULT_MODEL) == "moss"
    assert P.is_edit(P.Params(model=P.DEFAULT_EDIT_MODEL)) and not P.is_edit(P.Params())


def test_edit_validation(pictures):
    p = edit(pictures)
    P.validate(p)
    P.validate(replace(p, init_image=""))                       # a new picture from the reference alone
    with pytest.raises(ValueError, match="one to edit, or reference pictures"):
        P.validate(replace(p, init_image="", references=""))
    P.validate(replace(p, init_image="", references=json.dumps(pictures)))     # three references, no picture
    with pytest.raises(ValueError, match="room for 2 reference pictures"):
        P.validate(replace(p, references=json.dumps(pictures)))
    with pytest.raises(ValueError, match="Describe the change"):
        P.validate(replace(p, prompt=" "))
    with pytest.raises(ValueError, match="Repaint"):
        P.validate(replace(p, mask_image=pictures[2]))
    with pytest.raises(ValueError, match="Schedule"):
        P.validate(replace(p, steps=4, sigmas="1, 0.9, 0.7, 0.02"))


def test_edit_record_round_trip(pictures):
    p = edit(pictures)
    record = P.to_record(p)
    assert record["blokjutsu"]["references"] == pictures[1:2]
    assert P.from_record(record) == p
    assert P.references(P.from_record(record)) == pictures[1:2]


def test_edit_pipeline_arguments(pictures):
    p = edit(pictures, cfg=4.0, negative_prompt="")
    k = P.edit_kwargs(p)
    assert k["negative_prompt"] == " " and k["true_cfg_scale"] == 4.0 and k["num_inference_steps"] == p.steps
    assert P.edit_kwargs(replace(p, cfg=1.0))["negative_prompt"] is None


def test_lora_family_must_match_edit_model(tmp_path, monkeypatch, pictures):
    from test_lora import peft, safetensors
    monkeypatch.setenv("BLOKJUTSU_HOME", str(tmp_path / "home"))
    info = R.add(safetensors(tmp_path / "gouache.safetensors", peft(layers=(0,))), {"name": "Gouache"})
    p = edit(pictures, loras=R.dumps([R.entry(info)]))
    with pytest.raises(ValueError, match="is for MOSS-Image, not Qwen-Image-Edit"):
        R.check_entries(p.loras, M.family_of(p.model))


def test_areas_in_an_edit(pictures, tmp_path):
    from blokjutsu import areas as A
    from blokjutsu import store
    areas = [{"box": [0.4, 0.4, 0.6, 1.0], "text": "remove the phone and its tripod"}]
    p = edit(pictures, prompt="", areas=A.dumps(areas), keep_rest=True)
    P.validate(p)                                            # the areas' instructions are enough
    assert P.edit_prompt(p).startswith("Picture 3 is a copy of picture 1 with an area marked.")   # after picture 2
    with pytest.raises(ValueError, match="room for 1 reference picture"):
        P.validate(replace(p, references=json.dumps(pictures[1:3])))
    with pytest.raises(ValueError, match="needs at least one area"):
        P.validate(replace(p, areas="", prompt="x"))
    with pytest.raises(ValueError, match="Describe the change"):
        P.validate(replace(p, areas=A.dumps([{"box": [0, 0, 1, 1], "text": ""}])))
    assert P.from_record(P.to_record(p)) == p
    marks = A.draw_marks(Image.open(pictures[0]), areas)
    result = Image.new("RGB", (64, 48), (10, 200, 30))
    entry = store.save(tmp_path / "out", p, result, images={"marks.png": marks})
    assert (entry.folder / "marks.png").exists() and (entry.folder / "picture-2.png").exists()
    assert Image.open(entry.image).getpixel((5, 5)) == (10, 200, 30)        # the edit, not the marked copy
    assert P.references(entry.params) == [str(entry.folder / "picture-2.png")]


def test_pictures_are_read_at_the_output_size():
    from blokjutsu.backend import reading_area
    assert reading_area(480, 640) == 480 * 640 and reading_area(320, 480) == 512 * 512   # small: down to a floor
    assert reading_area(800, 800) == 640000
    assert reading_area(1136, 1600) == 1024 * 1024           # large ones at Qwen's usual megapixel


def test_new_picture_from_references(pictures, tmp_path):
    from blokjutsu import store
    p = edit(pictures, init_image="", references=json.dumps(pictures[:2]), prompt="the cat from picture 1 "
             "wearing the hat from picture 2, on a beach", width=96, height=64)
    P.validate(p)
    assert P.first_reference(p) == 1
    entry = store.save(tmp_path / "out", p, Image.new("RGB", (96, 64)))
    assert P.references(entry.params) == [str(entry.folder / "picture-1.png"), str(entry.folder / "picture-2.png")]
    assert not entry.params.init_image
