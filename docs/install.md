---
title: Install and uninstall
parent: Reference
nav_order: 4
---

# Install and uninstall

{% include download.html %}

## What you need

- **Mac:** Apple silicon (M1 or later), macOS 12.3 or later
- **Memory:** 32 GB or more; 48 GB or more is comfortable ([why](performance.md))
- **Disk:** about 100 GB free, mostly for the models
- **Internet:** only for downloading the app and, once, the models

## Installing

1. Open the downloaded `Blokjutsu-{{ site.release.version }}.dmg`. A window opens with Blokjutsu and your Applications folder.
2. Drag **Blokjutsu** onto **Applications**.
3. Eject the disk image (in the Finder sidebar), and move it to the Trash if you like.
4. Open Blokjutsu from Applications, Launchpad, or Spotlight. The first time, macOS says it was downloaded from
   the internet and asks whether to open it; click **Open**. Apple has checked it, so this is the only question.

## The model download

The first time Blokjutsu opens, it asks before downloading the MOSS-Image model: about 30 GB from
[Hugging Face](https://huggingface.co), a site that hosts open AI models. The dialog says exactly what is fetched
and what is sent. Click **Download**, or **Not Now** to do it later from **File → Download Model…**.

![The download dialog: what is downloaded (MOSS-Image-SFT with its text encoder and image decoder), its size, where it comes from, where it is saved, and what is sent, with Not Now and Download buttons](assets/screenshots/download.webp){: width="520" }

The download takes a while on a typical home connection. You can cancel it; when you start again it carries on
where it left off. The model is stored in Blokjutsu's own folder, which is kept out of Time Machine backups and
Spotlight ([why, and how to change it](local.md#backups-and-spotlight)).

[Editing](editing.md) needs the editing model (about 58 GB), offered the first time you edit.
[Describing images](describing.md) and Enhance Prompt need the captioning model (2 GB), offered the first time
you use them.

## Updating

Download the new version and drag it onto **Applications** as before, choosing **Replace**. Your images,
settings, and models are kept. Each Blokjutsu release uses the model versions it was tested with and fetches a
newer one only if that release moves to it.

## Uninstalling

**Before uninstalling**, consider **File → Delete All History…** to delete your images and history
([what it deletes](history.md#deleting-your-history)).

Drag **Blokjutsu** from Applications to the Trash. That removes the app, but keeps your images, your
settings, and the models.

The models take about 90 GB. To remove them as well, with everything else Blokjutsu keeps:

1. In Finder, choose **Go → Go to Folder…**, type `~/Library/Application Support`, and press Return.
2. Move the folder `Blokjutsu.noindex` to the Trash, and empty the Trash.

That folder also holds the images in the default Output folder, so move any you want to keep first. Images in
an Output folder you chose yourself are not in it.

Other ways to install, from Terminal or with Python, are described in the
[README on GitHub](https://github.com/formdo/blokjutsu#install).
