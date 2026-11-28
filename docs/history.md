---
title: Your history
parent: Making images
nav_order: 8
---

# Your history

The right half of the window lists every image in the **Output** folder, newest first, with its settings and
prompt. The text can be selected and copied.

Click an image to see it larger in a window of its own. An edit or repaint also shows, as small images under
it, the images it started from; click one to see it larger.

| button | does |
|---|---|
| Use as Input | puts it under Start from image with **Edit** chosen, ready for an [instruction](editing.md); choose **Repaint** there to [redraw it](repainting.md) instead |
| Reuse Settings | puts its prompt and all settings back in the controls, its layout or selected areas included |
| Copy Prompt | to the clipboard |
| Show in Finder | its folder, with its settings and the images it was made from |
| Delete | removes it, permanently, after asking |

Right-click (or Control-click) a card for the rest: **Generate Similar Image** ([variations](variations.md) of
it; not for edits), **Edit Layout…** (for an image made from a [layout](layouts.md): its settings back, and its
layout open over it), **Describe Image…**, **Copy Seed** and **Open in Preview**. A long prompt scrolls.

## Where images are kept

Each image has its own numbered folder in the Output folder, holding `image.png` and `parameters.json` (its
settings), plus the input image and selection if it had them. **File → Show Output Folder in Finder** opens the Output folder in Finder.
The default Output folder is kept out of backups and Spotlight; choose another Output folder to allow Time
Machine backups and Spotlight
([Backups and Spotlight](local.md#backups-and-spotlight)).

## Settings travel with the image, if you want

Each image's settings are in the `parameters.json` beside it; the PNG itself holds only the image. Turn on
**Settings in PNG** in Settings… to write the settings into the PNG too, so an image you share or move
still says how it was made. **File → Import Parameters…** reads them back from a `parameters.json`, or from a
PNG saved with that setting on.

## Deleting your history

**Delete All History…** (in the File menu) asks first, then deletes your history. **It is deleted permanently, not
moved to the Trash, so this can't be undone.**

**What is permanently deleted**

- every image folder in every Output folder Blokjutsu has saved to
- the app's log
- scratch files from the area editors
- the small file the live preview builds from your images
- the prompt, layout and settings in the controls, and prompts cached in memory

**What is kept**

- your Settings
- the downloaded models and your LoRAs
- files of your own in an Output folder: only folders Blokjutsu made (each with a `parameters.json`) are deleted

See [Running locally](local.md#where-blokjutsu-keeps-things) for a list of every file Blokjutsu writes.
