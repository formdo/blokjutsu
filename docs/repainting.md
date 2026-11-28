---
title: Repainting images
parent: Making images
nav_order: 4.2
---

# Repainting images

**Repaint** (choose it under **How** in **Start from image**) redraws an image from your prompt. **Change** says
how far the new image may move from the one you start with.

Click the image to see it larger in a window of its own. Any image in Blokjutsu opens that way. The size and these
buttons appear under the image. **Size** is set to the image's shape (up to about 2 megapixels) when it arrives.
Click the size line to set it back after changing it.

| button | does |
|---|---|
| Choose Image… | picks an image from your Mac |
| Select Areas… | opens the area editor. Its **Clear** lets the whole image change again |
| Describe Image… | writes a description you can use as the prompt |
| Remove | takes the image out of the box (the file is not touched) |

## Change

**Change** sets how far the new image may move from yours, from 0.01 to 1. The
[examples](examples.md#starting-from-an-image) show a baseball card across the range.

| Change | result |
|---|---|
| 0.01–0.2 | almost identical: cleaner, sharper, slightly retouched |
| 0.25–0.7 | same image with details redone, colors and layout kept |
| 0.75–0.85 | same pose and framing. The prompt sets colors, clothes, light, and lettering |
| 0.9–0.95 | a new image with a similar subject and layout |
| 1.0 | only the prompt matters. Your image is ignored, except outside a selected area |

## Prompting

The prompt matters at every setting of **Change**. Describe the image you want to end up with, not the change
you want made. **Describe Image…** is a quick way to get a prompt that matches your image, ready to edit.

## Changing part of an image

**Select Areas…** opens the area editor.

![The area editor: the ice cream image cropped to the cherry and vanilla bowls, with the PLAIN card painted red so it can be rewritten](assets/screenshots/area-editor.webp)

Here the image is cropped to two bowls, and the card reading PLAIN is painted, ready for a prompt that says
"VANILLA" instead.

- **Paint** over what should change. It shows in red. **Erase**, or hold Option (⌥) while painting, removes paint.
  **Clear** removes it all.
- **Brush size** and **Feather size** (how softly the new part blends in) are beside them.
- The selection is kept when you close the window, and shows in red on the image.

Then write a prompt for the whole image as it should end up, set **Change**, and **Generate**. Only the
selected area changes. The rest stays exactly as it was.

- Replace something: **Change 1.0**, and a prompt describing what should be there
- Fix or restyle something: **Change 0.5–0.8**

![The main window after the change: the cropped image with the card now reading VANILLA at the top of the history, the original three-bowl image below it, and on the left the starting image with its painted card and Change set to 0.90](assets/screenshots/inpainted.webp)

The prompt now names the cards "CHERRY" and "VANILLA". On the left, **Start from image** shows the cropped image
with the painted card. On the right is the result, with the original below it.

## Extending and cropping

In the same editor, **Extend (+) or crop (−)** adds space to any side, or trims it. Or drag the dashed edge:
outward to extend, inward to crop. Cropped parts show faintly, and new space shows in red. Paint under a cropped
part is kept, so you can adjust the crop and the paint in either order. Only what is inside the frame is used.

New space is always filled in from scratch to match the image, so Blokjutsu sets **Change** to 1.0 when you
extend. A crop alone simply gives you a smaller starting image.

## Making an image bigger

To make an image bigger:

1. **Start from image** with the image, choosing **Repaint**. Size is set to the image's.
2. Step the size beside **Aspect** up to the size marked ×1.5, ×2, or more (up to about 4 megapixels).
3. Set **Change** low. **0.01** keeps the image exactly and sharpens it, quickly. **0.05–0.1** lets the model
   add new fine detail, more slowly.
4. Use the image's own prompt (**Copy Prompt** on its card, then paste it) or **Describe Image…**.
