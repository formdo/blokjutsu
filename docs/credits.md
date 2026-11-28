---
title: Credits and licenses
nav_order: 5
---

# Credits and licenses

Three open models do the work, all running on your Mac:

- **New images**: [MOSS-Image](https://github.com/OpenMOSS/MOSS-Image), by the OpenMOSS Team and MOSI.AI
  ([technical report](https://arxiv.org/abs/2610.23374)).
- **Edits**: [Qwen-Image-Edit-2511](https://huggingface.co/Qwen/Qwen-Image-Edit-2511), by the Qwen Team
  ([technical report](https://arxiv.org/abs/2508.02324)).
- **Describing images and enhancing prompts**: [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B), by the Qwen
  Team, a multimodal language model that is also MOSS-Image's text encoder.

All of the image-making is theirs. Blokjutsu is an independent project, not affiliated with or endorsed by any
of them.

## MOSS-Image

- Repository: [github.com/OpenMOSS/MOSS-Image](https://github.com/OpenMOSS/MOSS-Image)
- Technical report: [arxiv.org/abs/2610.23374](https://arxiv.org/abs/2610.23374)
- User guide: [USERGUIDE.md](https://github.com/OpenMOSS/MOSS-Image/blob/main/USERGUIDE.md)

If you use images or results from Blokjutsu in research, please cite the models used: for new images,
MOSS-Image:

{% raw %}
```bibtex
@misc{mossimage2026,
  title        = {MOSS-Image},
  author       = {{OpenMOSS Team}},
  year         = {2026},
  howpublished = {\url{https://github.com/OpenMOSS/MOSS-Image}}
}
@misc{mossimage2026report,
  title         = {MOSS-Image Technical Report},
  author        = {{MOSI.AI}},
  year          = {2026},
  eprint        = {2610.23374},
  archivePrefix = {arXiv},
  url           = {https://arxiv.org/abs/2610.23374}
}
```
{% endraw %}

For edits, Qwen-Image:

{% raw %}
```bibtex
@misc{wu2025qwenimage,
  title         = {Qwen-Image Technical Report},
  author        = {Chenfei Wu and others},
  year          = {2025},
  eprint        = {2508.02324},
  archivePrefix = {arXiv},
  url           = {https://arxiv.org/abs/2508.02324}
}
```
{% endraw %}

## Models

MOSS-Image's model is published on Hugging Face as MOSS-Image-SFT (and the untuned MOSS-Image-Base). Its text
encoder and image decoder, from Qwen and FLUX.2, are included in that download.

| model | by | license |
|---|---|---|
| [MOSS-Image-SFT](https://huggingface.co/OpenMOSS-Team/MOSS-Image-SFT), [MOSS-Image-Base](https://huggingface.co/OpenMOSS-Team/MOSS-Image-Base) | OpenMOSS Team | Apache-2.0 |
| [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B): MOSS-Image's text encoder; its output layer is downloaded separately for describing | Qwen Team, Alibaba Cloud | Apache-2.0 |
| [FLUX.2 VAE](https://github.com/black-forest-labs/flux2): MOSS-Image's image decoder | Black Forest Labs | Apache-2.0 |
| [Qwen-Image-Edit-2511](https://huggingface.co/Qwen/Qwen-Image-Edit-2511): the editing model, with its own text encoder (Qwen2.5-VL-7B) and image decoder | Qwen Team, Alibaba Cloud | Apache-2.0 |

## Libraries

PyTorch and torchvision (BSD-3-Clause), Diffusers, Transformers, Accelerate, huggingface_hub, and safetensors
(Apache-2.0, Hugging Face), PySide6 / Qt (LGPL-3.0), Pillow (MIT-CMU), NumPy and httpx (BSD-3-Clause), PyObjC
(MIT), and uv (Apache-2.0 / MIT, Astral) for installing. This guide is built with
[Jekyll](https://jekyllrb.com) (MIT) and the [Just the Docs](https://just-the-docs.com) theme (MIT).

## Open source

Blokjutsu, MOSS-Image's code, MOSS-Image's model weights (including the Qwen3.5-9B text encoder and FLUX.2
image decoder inside them), and Qwen-Image-Edit-2511 are all released under the Apache License 2.0. Anyone may use, study, change, and
share them, for any purpose, commercial or not, provided the license and copyright notices are kept and changes
are noted. The license also grants the patent rights needed to use them.

## Images in this guide

The ice cream images and the examples were made with Blokjutsu. The baseball card used as a starting image in
[Examples](examples.md#starting-from-an-image) is [Cy Young, Cleveland Naps, baseball card portrait], card set
White Borders (T206), issued by the American Tobacco Company, 1909–1911, from the Library of Congress, Prints and
Photographs Division (Benjamin K. Edwards Collection), with no known restrictions on publication
([loc.gov/pictures/item/2008676577](https://www.loc.gov/pictures/item/2008676577/)).

The photograph in [Describing images](describing.md) ([original](assets/examples/describing/sunday-cyclists-1942.jpg)) is "Sunday cyclists in East Potomac Park, Washington, D.C." by Marjory Collins, June–July 1942, from the Library
of Congress's Farm Security Administration/Office of War Information collection, which is in the public domain
([loc.gov/item/2017825632](https://www.loc.gov/item/2017825632/)).

## Blokjutsu

Written by Bob Carpenter together with Claude, Anthropic's AI model. Copyright 2026 Bob Carpenter, Apache
License 2.0. Two files come from MOSS-Image's own code (also Apache-2.0): `blokjutsu/moss_image.py`, copied
unchanged, and `blokjutsu/moss_forward.py`, adapted from it. To cite Blokjutsu itself, use the "Cite this repository" button on
[GitHub](https://github.com/formdo/blokjutsu).

## Etymology

**Blokjutsu** (BLOK-joot-soo, /ˈblɒk.dʒuː.tsuː/), *noun*. The art of the block.

From Danish *blok*, "block," and Japanese *jutsu* (術, じゅつ), "art" or "technique." The name comes from how
MOSS-Image works: it treats an image as blocks of pixels, each 16 × 16 square one unit for the model, and
transforms them step by step from noise into the finished image.

## Design inspiration

The block designs in the icon and the app draw on

- the [Kohs block design test](https://en.wikipedia.org/wiki/Kohs_block_design_test){:target="_blank"},
  introduced by Samuel C. Kohs in 1920: colored cubes, some faces split diagonally, arranged to match a pattern
- [Froebel's gifts](https://en.wikipedia.org/wiki/Froebel_gifts){:target="_blank"}, the wooden building blocks of
  Friedrich Fröbel's first kindergartens
- the primary colors and simple geometry of the [Bauhaus](https://en.wikipedia.org/wiki/Bauhaus){:target="_blank"}
