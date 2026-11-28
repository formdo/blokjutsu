---
title: LoRAs
parent: Making images
nav_order: 6
---

# LoRAs

A LoRA is a small add-on for a model. Some teach it a style or a subject, such as gouache painting, a comic
artist's line, or a particular product. Others make it much faster. People share them on Hugging Face:
[LoRAs for MOSS-Image](https://huggingface.co/models?other=base_model:adapter:OpenMOSS-Team/MOSS-Image-Base){:target="_blank"}.
Blokjutsu can use several at once. Each has its own strength.

## Adding a LoRA

1. Switch on **LoRAs** in the controls and click **Choose LoRAs…**. Tick the LoRAs to use, and **Close**.
2. To add a new one, click **Manage LoRA Library…** (also in the File menu), then **From Hugging Face…**. Paste
   its link, such as `https://huggingface.co/axiomofmind/Moss-image-gouache-lora`, and click **Download**.
   Blokjutsu checks that it fits one of its models before downloading it. Check the name and trigger word it
   found, then click **Done**.
3. Or click **From a File…** to add a `.safetensors` file you already have. If you put the LoRA's `README.md` from
   its Hugging Face page beside the file, Blokjutsu reads the trigger word and other details from it too.

**Choose LoRAs…** lists only the LoRAs that fit the model in use: MOSS-Image for new images and Repaint, the
editing model for Edit. A LoRA made for MOSS-Image-Base works with MOSS-Image-SFT too.

Clicking **Download** is the only time Blokjutsu contacts Hugging Face for a LoRA.

## Trigger words

Many LoRAs respond to a **trigger word**, such as `moss_vgouache_style`. When you add one, Blokjutsu puts its
trigger word at the start of your prompt, tinted. If you edit the word, the tint goes, and the LoRA's row offers
**Add to Prompt**. Taking a LoRA off removes its trigger word from the prompt.

Some LoRAs have no trigger word. They change every image they are used for, and their row says so.

If Blokjutsu finds no trigger word, or the wrong one, type it as the LoRA's **Trigger** in **Manage LoRA
Library…**.

## Strength

Each LoRA has a strength: 0 is off, 1 is as it was trained. Most LoRAs look best between 0.6 and 1.2. Past that
they tend to overpower the image. When a LoRA's page recommends a strength, it starts there.

Switching **LoRAs** off makes images without them. The list is kept for when you switch it on again.

## Fast LoRAs and their settings

Some LoRAs make images in a few steps instead of 30, but only with the settings they were trained for, such as
"4 steps, adherence 1". When a LoRA's page gives its settings, the LoRAs section offers **Use *name*'s Settings**.
If the page doesn't say, type them as the LoRA's **Settings** in **Manage LoRA Library…**, the way the page puts
them: `8 steps, adherence 1`.

A 4- or 8-step LoRA makes an image several times faster. Far outside the sizes they were trained at (much
smaller, or larger than about 2 megapixels), *their images may suffer*.

## Your LoRAs

LoRAs are copied into Blokjutsu's own folder, so an image made with one can always be made again. Each image
records the LoRAs it used and their strengths. **Reuse Settings** puts them back.

**Manage LoRA Library…** renames LoRAs, sets their trigger words, starting strengths and settings, and deletes
them. It asks first only if one came from a file, since a LoRA from Hugging Face can be downloaded again.
