# Changelog

## 2.0.0 (2026-11-28)

- **Edit**: change a picture as the prompt instructs ("make it night", "replace the dog with a cat"), with Qwen's
  editing model, Qwen-Image-Edit-2511, optionally using up to two more pictures ("the hat from picture 2").
  Start from image → How: **Edit** (the default) or **Repaint**; cards have **Use as Input**. Repaint and Edit each keep
  their own steps, adherence and LoRAs. With about 128 GB of memory or more, the generation and editing models
  stay loaded together
- User's Guide: an Editing pictures page
- Removing the last LoRA no longer switches the LoRAs section off
- Quitting while pictures are generating asks **Quit & Discard** or **Cancel**
- Edits show the picture taking shape as the steps go by; MOSS-Image's own advanced settings are greyed out in Edit
- Edit: smaller edits read their pictures at the output size, not always at 1 megapixel, so they take much less
  time
- Start from image: four buttons (Choose Image…, Select Areas…, Describe Image…, Remove); Select Areas… paints an
  area in Repaint and draws boxes in Edit, and each editor clears its own selection; the size line resets Size
- Cards: **Use as Input** (starts an edit), **Reuse Settings**, **Copy Prompt**, **Show in Finder** and a tall
  **Delete**; the rest (Generate Similar Image, Edit Layout…, Describe Image…, Copy Seed, Open in Preview) is on
  the card's right-click menu. Edits show the pictures they started from as small pictures, and a long prompt
  scrolls. Very tall pictures get narrower instead of taller than a 2:3 one
- **Model** is a menu among the first controls (hover over a model for what it is), listing **Local Edit Models**
  while Edit is chosen, with **Manage Model Library…** at its foot
- Steps and Images share a row; Adherence and Seed each have their own
- **Settings…** (⌘,) now holds the app-wide preferences (output folder, size step, Think first, Low memory,
  Settings in PNG) as well as live preview and image cache, applies changes at once, and has no OK or Cancel;
  Advanced options keeps only MOSS-Image's own settings
- Edit: extra pictures are added with a drop box like the main picture's (drop, or click to choose)
- Edit: **Select Areas…** draws numbered, coloured boxes on the picture, each with its own instruction.
  The edit model sees them on a marked copy (picture 2); the instruction this writes is shown, read-only, under
  the prompt. **Change only the selected areas** pastes just those areas onto the original, after undoing any
  small shift, so the rest is unchanged; the marked copy and the whole edit are saved beside the picture
- Edit: **Select Areas…** also extends or crops the picture; the added space is filled in
- Buttons and window titles are in title case, as on the Mac (**Use as Input**, **Describe Image…**)
- Closing the window leaves Blokjutsu running, renders included; **Window › Blokjutsu** (⌘0) or the Dock icon
  brings it back, and **Quit** (⌘Q) asks before discarding renders. **Window › Bring All to Front** added
- The **Model** menu shows the name on the left, shortened if need be, so its arrow always shows
- Settings: **App data** shows its folder with a folder button, like Output folder
- **Edit Layout…** is the layout button's name throughout; **Select Areas…** becomes **Edit Areas…** once there
  are areas. The prompt box just says "Describe the image"
- About Blokjutsu is the Mac's own About panel: icon, name, version, one line, copyright
- **View › Hide Controls** (⌃⌘S), or dragging the divider all the way left, shows only the pictures
- Help menu: **MOSS-Image** and **Qwen-Image-Edit** submenus, the latter with the Qwen-Image technical report and
  Qwen-Image-Edit-2511's page. The guide's credits and the README
  say which model does what: MOSS-Image new pictures, Qwen-Image-Edit-2511 edits, Qwen3.5-9B descriptions
- The controls panel can be narrower: Size, Aspect, Steps · Images, the prompt's buttons and Start from image's
  buttons wrap onto further lines instead of widening it; long model names are shortened in the Model menu
- The seed box is no longer cut off at the bottom
- The MP menu is now a stepper: its arrows, ↑ and ↓, or scrolling make the picture bigger or smaller in the
  same shape, through every size of that shape on the 16-pixel grid from 128 pixels on the shorter side to
  2048 × 2048 in area. For a shape of your own (typed into W and H), it steps through every size of exactly that
  shape; sizes at ×0.5, ×1.5, ×2, ×2.5, ×3 or ×4 of where you started say so
- Manage Model Library lists each model as a **Generator** or an **Editor**, and shows Settings only for your
  own models (empty means the defaults)
- Advanced options shows **Schedule** only while a fast LoRA's settings have set one, read-only, with × to go
  back to the sampler's own
- Edit makes a new picture from up to three reference pictures when the main box is left empty, at any Size
  (for example comic pages from character sheets)
- The divider between the controls and the pictures has a tab: click it to fold the controls away or bring
  them back
- Menus follow Apple's guidelines for a single-window app: **File › Close Window** (⌘W); the Window menu lists
  Minimize, Zoom, Bring All to Front, then the main window (⌘0) and any other open windows
- The terminal shows only errors (`--verbose` for more); the libraries' messages and progress bars are gone from
  it, and everything still goes to the log
- The layout editor's text boxes have their labels above them and resize like the main window's (Description,
  Style, Words); **Add Character** joins Add Text and Add Object; the Position and Size fields are gone, and
  dragged box edges land on multiples of 16 pixels (⌥ for single pixels). Its controls are on the left as in
  the main window, with the same divider and tab; the picture sits flush top left with the hints under it, and
  the "To do" note under it appears, in amber, only when something is missing, saying what to do ("Describe
  the whole picture."), and the empty boxes that need filling are tinted to match. The two delete buttons use the
  quieter red outline of the picture cards
- Edit's area editor matches: a rounded, resizable instruction box, tinted while the selected area has no
  instruction, a rounded list, and **Delete Selected Area** in the quieter red
- Quit & Discard hides the windows at once while the step in progress finishes, and no longer crashes if
  clicked twice
- User's Guide: Layouts adds a game card (with its layout to paste) and a character sheet
- A layout pasted as the prompt becomes the layout in use at once, with Size set to the size it was drawn for
- The layout window has the **Negative prompt** too, under Whole picture
- Edit with areas: your own pictures keep their numbers (picture 2, 3) and the marked copy comes after them; box
  numbers sit just outside their boxes and are never pasted back by Change only the selected areas
- Delete removes the selected area in the area editor, as in the layout editor
- Reuse Settings on a picture made without a layout takes the layout in use away too, asking first if no
  picture has been made from it
- The download window shows the moving logo in place of the app icon, not beside it
- Downloading the captioning head while Edit is chosen no longer compares it with the editing model's text
  encoder (and fails)
- Start from image's boxes say what they're for: "Drop an image here to start from" and "Drop a reference image
  here"
- The console no longer shows four harmless warnings (an unused VAE config field, two CUDA-only kernels, and
  torch.distributed redirects)
- In dark mode the empty history shows a half moon over the sea instead of a sunrise
- **Model** sits below Adherence, above Start from image, so the switched sections form one column
- Clicking any picture (on a card, under Start from image, in Describe Image) shows it larger in a resizable
  window of its own; Select Areas… is the way to the area editor
- The picture under Start from image fills the width, its height following its shape
- Progress bars on cards no longer show a clipped percentage
- Model downloads show the busy indicator and how many files are complete; their progress no longer stalls while
  large files arrive
- Steps default to 30 (was 20)
- Variation seed has a **Random** checkbox, like Seed; the seed row no longer shifts when Random is unticked
- Adherence starts at 1; at 1 the negative prompt is greyed out, since it isn't used
- LoRAs are filed under the model they fit (**Works with**); Choose LoRAs lists only those for the model in use
- LoRAs have **Settings** (steps, adherence, schedule), read from their page or typed in the library, with
  **Use Its Settings** under LoRAs, for fast (distilled) LoRAs; models' Settings can be typed too
- Advanced options: **Schedule**, a fixed list of noise levels for LoRAs trained on one

## 1.0.0 (2026-11-15)

- A layout set aside shows as a line under the prompt; one in use says **Layout in use:**
- Delete all history also deletes a layout set aside
- Closing Layout… on an empty layout (no boxes, no description) no longer leaves an empty layout in use
- Quitting stops background work first and skips Python's teardown, where macOS sometimes reported a crash
- Downloads show time so far, speed, and about how long is left
- **Output** moved into Advanced options
- **Model** is a row of its own, always showing the model in use, with **Change…**
- Closed sections say what they hold: Advanced options **Defaults** or which settings are changed; Start from
  image, Variations and LoRAs **Off**, and what they keep while off
- **Random** checkbox beside Seed, in place of “0 = random”; the number shows only when it's unticked
- Sizes below 1 MP shown to one figure (0.4 MP)
- Delete all history is in the File menu only
- Deleting a model always asks first, saying how much space it frees and whether it can be downloaded again
- **Your own models**: fine-tunes of MOSS-Image from Hugging Face, a folder, or a file, checked before
  download and sharing the parts they don't change. A **Model** section of its own (out of Advanced options)
  with **Choose model…** and **Manage Model Library…**, and a button for a model's recommended settings. The original models can be deleted and downloaded again
- User's Guide: a Your own models page
- Writing Tools, AutoFill, Dictation and Emoji & Symbols no longer appear in the Edit menu
- **LoRAs**: add them from Hugging Face (looked up and checked against MOSS-Image before anything is
  downloaded) or from a file, use several at once with a strength each, and see their trigger words tinted in
  the prompt. **Choose LoRAs…** ticks which to use; **Manage LoRA Library…** adds, renames, sets trigger words, and
  deletes. Each picture records its LoRAs. LoKr adapters work too
- User's Guide: a LoRAs page
- Text in the windows can be selected and copied, for error reports
- A busy indicator in the icon's colours while a LoRA is looked up and downloaded
- Buttons that open a window end in “…” (Describe Image…, Enhance Prompt…, Edit Layout…)

## 1.0.0rc4 (2026-11-10)

- **Layout editor** (Layout… beside the prompt): draw boxes for text and things on a canvas the size of the
  picture, give each a description and, for text, its words; the layout becomes the prompt, in MOSS-Image's
  compact form, and its boxes follow the picture's size. **Edit layout** on a picture's card opens its layout
  with the picture behind the boxes. **Remove Layout** sets it aside, kept for later; **Delete Layout** throws it
  away, asking first only if no picture keeps it
- User's Guide: a Layouts page, with an example on the home page
- **Open in Preview** is a button on each picture, in place of double-clicking it
- User's Guide: a shorter home page that leads straight into getting started; the app's name beside the icon
  in the header; the search under the menu, with no bar above the page; Examples under Making images; Install and Uninstall and
  Running locally under Reference; one page of frequently asked questions, troubleshooting included; one page
  for developers, with the technical notes; the BibTeX citation shows its authors again
- A local preview of the User's Guide (`docs/serve.sh`)
- The disk image opens on a window that says how to install, with larger icons

## 1.0.0rc3 (2026-11-08)

- Generate stays at the top of the controls while they scroll
- The Change control shows σ₀², spreading its useful range; older settings files keep their meaning
- A larger picture in the empty history
- User's Guide: the download button first; the sidebar grouped into Getting started, Making images, Reference,
  and About; a page on describing images; menus merged into Controls; timings for an M5 Max; the install page
  for the disk image only; and the developer material moved to CONTRIBUTING.md
- New baseball-card examples across the Change range and across seeds, and the Change guide redrawn from them
- Continuous integration moved to the current GitHub Actions, which run on Node.js 24

## 1.0.0rc2 (2026-11-06)

- A signed and notarized .dmg for installing without Terminal (`scripts/make_dmg.sh`), with Download for Mac
  buttons in the README and the User's Guide

## 1.0.0rc1 (2026-11-02)

First release candidate.

- Text to image, image to image, variations, inpainting, outpainting, cropping, and upscaling with MOSS-Image
- Describe Image and Enhance Prompt, using MOSS-Image's own text encoder
- Live previews, a history with each image's settings, and optional settings inside PNGs
- Local by design: models downloaded once, on request, with MOSS-Image pinned to a tested version and its pipeline
  code shipped in the package
- Everything kept in one folder, out of Time Machine backups and Spotlight by default
- One-line installer with tested library versions
- User's Guide with menus, examples of each setting, and measured timings
