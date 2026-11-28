---
title: Running locally
parent: Reference
nav_order: 3
---

# Running locally

Blokjutsu runs its models locally, on your Mac's own processor and memory. Your prompts, images, descriptions and
settings stay on your Mac. The internet is used only to download models, when you ask.

The models come from [Hugging Face](https://huggingface.co), a site that hosts open AI models.

## When Blokjutsu uses the internet

Blokjutsu only uses the internet when you click **Download** in a dialog that says exactly what will be fetched:

| download | when | size |
|---|---|---|
| the MOSS-Image model | first launch, or **File → Download Model…** | about 30 GB |
| the editing model | first edit | about 58 GB |
| the captioning model | first use of Describe Image or Enhance Prompt | 2 GB |

The Hugging Face libraries
Blokjutsu uses are told never to connect on their own, so they cannot check for updates or report usage.

## What a download sends

The names of the files requested, your Mac's internet address (as with any web request), and a short note of the
software versions. You are not logged in to anything. Nothing about your images or prompts is sent.

## Other connections

The Help menu's links open in your web browser. The app itself is downloaded from GitHub.

## What's inside an image file

Images are saved as plain PNG files holding only the image: no prompt, no settings, no date, no software
name. Each image's settings are kept in a separate `parameters.json` beside it.

**Settings in PNG** (in Settings…) writes the prompt and settings into each new PNG as well, so they travel
with the file. Blokjutsu asks you to confirm when you turn it on, because anyone you give the file to can read
them.

## Where Blokjutsu keeps things

Everything Blokjutsu writes, and what **Delete All History…** does with it:

| what | where | Delete all history |
|---|---|---|
| images: one folder each with `image.png`, `parameters.json`, and any input images and selection | the Output folder (by default `~/Library/Application Support/Blokjutsu.noindex/images/`), and any earlier Output folders | deleted |
| the log, `blokjutsu.log` and `console.log` | `…/Blokjutsu.noindex/logs/` | emptied |
| scratch files from the area editors | `…/Blokjutsu.noindex/work/` | deleted (otherwise after 30 days) |
| a small file the live preview needs, built from your images | `…/Blokjutsu.noindex/preview/` | deleted |
| prompt encodings | memory only | cleared |
| settings, including the last prompt | `…/Blokjutsu.noindex/settings.json` | prompt and controls reset; preferences kept |
| a lock that keeps Blokjutsu to one window | `…/Blokjutsu.noindex/instance.lock` | kept (holds no content) |
| the captioning model | `…/Blokjutsu.noindex/caption/` | kept |
| the MOSS-Image and editing models | `…/Blokjutsu.noindex/models/` | kept |
| your LoRAs and your own models | `…/Blokjutsu.noindex/loras/` and `…/Blokjutsu.noindex/model-library/` | kept |
| the app, with the Python it runs on inside it | `/Applications/Blokjutsu.app` | kept |

`…/Blokjutsu.noindex` is `~/Library/Application Support/Blokjutsu.noindex`.

## Backups and Spotlight

Blokjutsu's folder, `~/Library/Application Support/Blokjutsu.noindex`, is kept out of Time Machine backups and out
of Spotlight search. So by default:

- the models (about 90 GB, and downloadable again at any time) don't fill your backups
- your images, prompts, and settings aren't copied to a backup disk, and Spotlight doesn't index them

Folders in your home folder are normally backed up by Time Machine and indexed by Spotlight, so Blokjutsu marks
its own folder to opt out: Time Machine's exclusion flag (as set by `tmutil addexclusion`), and a name ending in
`.noindex`, which Spotlight skips. Nothing leaves your Mac either way: Spotlight's index stays on it, and Time
Machine copies only to the backup disk you set up.

**To back up your images**, choose an Output folder elsewhere, such as `~/Pictures/Blokjutsu`. Your Mac's usual
settings then apply to it: Time Machine backs it up and Spotlight indexes it, and if you choose a folder in
Documents with Desktop & Documents in iCloud turned on, it is copied to iCloud. Images already made stay in the
old folder. Move them in Finder if you want them in the history.

macOS itself also keeps some traces outside Blokjutsu's control:

- **Recent Items** in the Apple menu
- the last folder used in **Open and Save** windows
- the history of other apps you open an image in, such as **Preview**
- the **clipboard**, which keeps text you copied until you copy something else
