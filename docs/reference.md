---
title: Reference
nav_order: 3
has_children: true
has_toc: false
---

# Controls and menus

Click any control's bold name in the app for a one-line reminder.

## Prompt and negative prompt

What you want, and what you don't. Drag the small handle under a box to make it taller. See
[Writing prompts](prompts.md). **Edit Layout…** opens the [layout editor](layouts.md); while a layout is in use, the
prompt box shows its description, and a click opens it.

## Size

Width (**W**) and height (**H**) in pixels, always multiples of 16. The rotate button swaps them.

**Aspect** picks a shape (16:9, 3:2, 4:3, 1:1 and their portrait versions). Beside it, the size in megapixels
steps bigger or smaller in that shape with its arrows, the ↑ and ↓ keys, or scrolling, through every size of
exactly that shape whose sides are multiples of 16, from 128 pixels on the shorter side up to 2048 × 2048 pixels
in area (about 4.2 MP); W and H show each size. A shape that isn't on the list
shows as its ratio, such as 1.37:1, and the arrows then step through every size of exactly that shape, which may
be only a few: twice the size always fits if the result isn't too big, and half if both sides are multiples of 32.
Sizes at a round scale of where you started (×0.5, ×1.5, ×2, ×2.5, ×3, ×4) say so, for
[upscaling](repainting.md#making-an-image-bigger).

MOSS-Image works best around 1 to 2 megapixels: proportions, hands, and lettering come out better there, even
allowing for the extra pixels. Smaller sizes are fine for trying out ideas. Bigger images take longer: twice the
pixels takes more than twice the time. See the [size examples](examples.md#size).

## Images

How many images to make, one after another, with the same settings. Each gets its own seed.

## Seed

The number the randomness starts from. With **Random** ticked (the default) each image gets a new one; untick
it to show the number and keep it. The seed actually used is saved with every image, so the same seed and settings give the
same image again, and loading an image's settings unticks Random.

## Steps

How many refinement passes. More steps give cleaner detail and take longer. 30, the default, is usually all you
need; 20 is faster and often enough; MOSS-Image's authors recommend 50. See the [steps examples](examples.md#samplers-and-steps).

## Adherence

How literally the image follows the prompt (often called CFG). 4 is the sweet spot, and anything from 3 to 6
gives much the same image; much lower or higher values add artifacts. At 1, guidance is off: each step takes
half the time, but the prompt is barely followed, and the negative prompt isn't used (its box is greyed out).
Adherence starts at 1: values below it pull the image away from the prompt, toward unprompted abstraction, at
full cost. See the [adherence examples](examples.md#adherence).

## Model

The model that makes the image, a menu below Seed. It lists the models on this Mac under **Local Models**:
**SFT**, the polished model and the default; **Base**, the raw one people train their own versions from; and
[your own models](models.md); then **Manage Model Library…**. Hover over a model for a line about it. If a
model's page recommends settings, a button under the menu applies them. While Edit is chosen under Start from
image, the menu shows and lists the editing models instead (**Local Edit Models**).

## Start from image

Switch on to start from an image instead of from scratch. **How** chooses between **Edit** (the default), where an
editing model changes it as the prompt instructs, optionally with up to two more images
([Editing images](editing.md)), and **Repaint**, where MOSS-Image redraws the image from the prompt
([Working from an image](from-a-picture.md)).

## Variations

Switch on to make close variations of an image. See [Variations](variations.md).

## LoRAs

Switch on to use LoRAs, each with a strength; **Choose LoRAs…** ticks which. A LoRA whose page gives settings
offers **Use Its Settings**. See [LoRAs](loras.md).

## Advanced options

Leave these alone unless you're curious. **Reset Advanced** puts them back. They apply even when the section is
closed, so its title then says **Defaults** or which settings are changed.

A closed **Start from image**, **Variations** or **LoRAs** section is off, and says **Off**. LoRAs keeps its
list for when you switch it back on, and says which; Start from image keeps its images, areas and references
the same way.

| control | what it does |
|---|---|
| Sampler | the method that turns noise into an image; see [Samplers](#samplers) |
| SDE noise η | only for the Euler SDE sampler: how much fresh randomness each step adds |
| Shift | balances effort between overall layout (higher) and fine detail (lower); default 5 |
| Uncond skip, SLG layers, SLG scale, Skip interval | MOSS-Image's built-in quality boosts; defaults are best |
| Max tokens | the longest prompt the model reads; longer prompts are cut |
| Schedule | shown only while set: a fixed list of noise levels, one per step, that some fast LoRAs need, set by **Use Its Settings**; × goes back to the sampler's own. Steps follows it while it is set ([fast LoRAs](loras.md#fast-loras-and-their-settings)) |

### Output

(In **Settings…**.)

The folder where images are saved, one sub-folder per image. The folder button chooses another; Blokjutsu
offers to create it if it doesn't exist. The default is kept out of Time Machine backups and Spotlight; a folder
you choose follows your Mac's usual settings ([Backups and Spotlight](local.md#backups-and-spotlight)).

## Samplers

The sampler is the method that turns noise into an image, one step at a time. **Steps** is how many steps it
takes.

| sampler | name in full | when to use it |
|---|---|---|
| **Euler** | Euler's method, the simplest way of following a path in small steps | the default, and what MOSS-Image was tested with; best at 20 to 50 steps |
| **Euler SDE** | Euler's method for a stochastic differential equation: some fresh randomness is added at each step | more varied texture, sometimes softer; **SDE noise η** sets how much randomness |
| **DPM++ 2M** | DPM-Solver++ (Diffusion Probabilistic Model solver), second order, multistep | far fewer steps: around 10 steps already gives a good image, because each step also uses the one before |
| **UniPC** | Unified Predictor–Corrector: each step is predicted, then corrected | also for few steps; an alternative to DPM++ 2M |

DPM++ 2M and UniPC are general-purpose samplers rather than MOSS-Image's own, so results can differ a little from
Euler at the same seed. [Examples](examples.md#samplers-and-steps) shows all four side by side at 5 to 50 steps.

## Describe Image and Enhance Prompt

Both use MOSS-Image's own text encoder (the part that reads prompts) to write text. The first use asks to
download a 2 GB extra piece of it.

- **Describe Image…** (on each image, and in Start from image) writes a short, a medium, and a long description
  of an image; see [Describing images](describing.md).
- **Enhance Prompt…** (above the prompt box) rewrites your prompt in three lengths.

Each version has **Use as Prompt** and **Copy** under it. A description takes from a few seconds to a minute;
with **Think first** on, several minutes.

## Menus

Everything in the menus, menu by menu. Items marked *macOS* are added by the Mac to every app.

### Blokjutsu

- **About Blokjutsu**: the version and copyright; credits and licenses are in [this guide](credits.md).
- **Settings…** (⌘-comma): preferences for the app as a whole, apart from the settings for each image. Changes
  apply at once; close the window when done.
  - **Output folder**: where images are saved; see [Output](#output).
  - **Size step**: how much the W and H arrows change the size.
  - **Think first**: Describe Image and Enhance Prompt plan before writing: slower, more accurate. Off each time
    Blokjutsu starts.
  - **Low memory**: sets the text encoder aside after each prompt, to save memory; on automatically below 48 GB
    ([why](performance.md)).
  - **Settings in PNG**: also writes the prompt and settings inside each new PNG file; off by default, and asks
    you to confirm when turned on ([more](local.md#whats-inside-an-image-file)).
  - **Live preview**: show the image forming while it generates.
  - **Image cache**: memory used to keep history images ready for smooth scrolling.
  - **App data**: the folder with Blokjutsu's settings, logs, models, and (by default) your images. It can't be
    changed; its folder button shows it in Finder.
- **Services** (*macOS*): lets other apps act on what you've selected in Blokjutsu. Select some prompt text, for
  example, and Services offers what your Mac's apps can do with text, such as making a note or searching the web.
  The list depends on the apps you have. **Services Settings…** opens System Settings, where the checkboxes turn
  each service on or off in every app's Services menu and right-click menu. Blokjutsu doesn't use Services
  itself.
- **Hide Blokjutsu** (⌘H), **Hide Others** (⌥⌘H), and **Show All** (*macOS*): hide or show windows.
- **Quit Blokjutsu** (⌘Q).

### File

- **Generate** (⌘-Return): the same as the **Generate** button.
- **Manage Model Library…**: [your own models](models.md): add, rename, delete; download an original again.
- **Manage LoRA Library…**: your [LoRAs](loras.md): add, rename, set trigger words and starting strengths, delete.
- **Import Parameters…** (⌘O): sets the controls from a `parameters.json` file, or from a PNG made with
  **Settings in PNG** turned on. Use it to repeat or adjust an image someone sent you.
- **Show Output Folder in Finder**: opens the folder your images are saved in.
- **Show App Data in Finder**: opens the folder with Blokjutsu's settings, logs, and models.
- **Download Model…**: downloads the MOSS-Image model, or checks for and fetches only the files that have
  changed. It asks before anything is downloaded.
- **Download Captioning Model…**: downloads the extra piece that Describe Image and Enhance Prompt need. It asks
  before anything is downloaded.
- **Delete All History…**: permanently deletes your images and everything made from your prompts. See
  [Your history](history.md#deleting-your-history).
- **Close Window** (⌘W): closes the front window.

### Edit

These work in whichever text box you're typing in.

- **Undo** (⌘Z) and **Redo** (⇧⌘Z): step back and forward through your typing. After **Use as Prompt**,
  ⌘Z brings back your own prompt.
- **Cut** (⌘X), **Copy** (⌘C), and **Paste** (⌘V). **Copy** also works on text you've selected on an image's
  card, such as its prompt.
- **Select All** (⌘A).
- **Start Dictation…** (*macOS*): type by speaking.
- **Emoji & Symbols** (*macOS*): insert special characters.

### View

- **Hide Controls** (⌃⌘S): shows only your images; **Show Controls** brings the controls back at their width.
  So do the small tab in the middle of the divider, whose arrow points the way the controls will go, and
  dragging the divider all the way to the left.
- **Appearance**: **System** follows your Mac's light or dark setting; **Light** or **Dark** keeps Blokjutsu
  that way whatever the Mac uses.
- **Enter Full Screen** (*macOS*, ⌃⌘F).

### Window

- **Minimize** (⌘M): sends the front window to the Dock.
- **Zoom**: makes the front window fill the screen without going full screen; choose it again to restore it.
- **Bring All to Front**: brings Blokjutsu's windows in front of other apps' windows.
- **Blokjutsu** (⌘0): brings the main window back. Closing it (⌘W) leaves Blokjutsu running, images still
  generating; this, or clicking Blokjutsu in the Dock, reopens it.
- Below it, Blokjutsu's other open windows (images, Settings, the log…), the front one checked.
- Anything else in this menu, such as arranging windows on the screen, is added by macOS.

**Quit Blokjutsu** (⌘Q, in the Blokjutsu menu) asks first if images are still generating: **Quit & Discard**
or **Cancel**.

### Help

- **Search** (*macOS*): finds any menu item by name.
- **Blokjutsu User's Guide**: this guide, in your web browser.
- **MOSS-Image** › **User Guide**, **Technical Report (arXiv)**, **Code on GitHub**: the generation model's own
  pages, in your web browser.
- **Qwen-Image-Edit** › **Technical Report (arXiv)**, **Model on Hugging Face**: the editing model's.
- **Show Log**: opens Blokjutsu's log file. If something goes wrong, the full error is there; include it when
  [reporting a problem](faq.md#when-something-goes-wrong).
