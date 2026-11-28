---
title: Editing images
parent: Making images
nav_order: 4.5
---

# Editing images

**Edit** changes an image the way you tell it to: "make it night", "replace the dog with a cat", "add the word
OPEN to the sign above the door". It keeps the rest of the image as it was.

## Making an edit

1. Switch on **Start from image** and choose the image, or click **Use as Input** on one of your images.
2. Under **How**, choose **Edit** (the default). The other choice, [Repaint](repainting.md), redraws the image
   from your prompt.
3. Write the change as the prompt, as an instruction: "change the jacket to red leather".
4. Click **Generate**.

**The first time**, Blokjutsu offers to download **the editing model** (about 58 GB). The card shows the edit
taking shape as the steps go by.

**Edit redraws the whole image**, so parts you didn't ask to change can shift a little, faces especially. Saying
what to keep helps (for example, "sharpen this photo and keep every face exactly as it is"). For changes to one
part only, see [Editing parts of an image](#editing-parts-of-an-image).

## Using more than one image

**Add up to two more images** in the box for reference images under the main image. Drop an image on it, or
click it to choose one. The image being edited is **picture 1**, and the others are **picture 2** and **picture
3**. Refer to them by number in the instructions: "the woman from picture 1 wearing the dress from picture 2".
These are the names the model itself uses.

Click any image, the one being edited included, to see it larger in a window of its own.

## Making a new image from reference images

**Leave the main box empty** and drop up to three images in the box for reference images. They become picture 1
to picture 3, and Edit makes a new image from them instead of editing one. Set **Size** to the size the new image
should be, and describe it, naming the images: "the knight from picture 1 and the dragon from picture 2 facing
each other on a cliff at dawn".

**Use one figure per reference image.** A character sheet with several views of one character can lead to
several copies of the character in the result.

## Editing parts of an image

**Select Areas…** opens the image in a window where you draw boxes on it:

- **Drag** on the image to draw a box. Drag a box to move it, or its handles to resize it.
- **Give each box its own instruction**, such as "remove the phone and its tripod". The instruction box is
  tinted yellow until you do.
- **Up to six boxes.** Each is numbered in its own colour (1 red, 2 blue, 3 green, …).
- **The Delete key** deletes the selected box. **Clear All** deletes them all.

The prompt can still add anything that applies to the whole image.

**The instructions are shown under the prompt**, exactly as sent ("Picture 2 is a copy of picture 1 with 2 areas
marked…"). Blokjutsu draws your boxes on a copy of the image and gives the copy to the model too, so the model
can see where they are.

**Change only the selected areas** keeps everything outside the boxes exactly as it was. Without it, the model
redraws the whole image, so faces and fine detail can drift. With it, only the boxed parts of the edit are
pasted back onto the original, with soft edges.

**Boxes take one of the three images** the model can read: with boxes, there is room for one reference image.
Choosing a different image clears the boxes.

## Extending or cropping

**Extend (+) or crop (−)**, at the top of the same window, adds space on any side (a positive number of pixels)
or cuts it off (a negative one). The new size and shape show under the image, and become the edit's **Size**.

**Added space is filled in** to continue the scene. A prompt saying what should be there helps: "more of the
beach, with the pier on the right". With **Change only the selected areas**, only the boxes and the added space
change.

## Settings

These work as for new images:

- **Size**: the edited image's size. It starts at the size of the image you chose, but can be larger, smaller, or
  another shape. Edits do best near 1 megapixel. Much larger takes longer and isn't sharper.
- **Images**: several edits at once, each from its own seed.
- **Seed**, **Steps**, **Adherence** and the **negative prompt** (used when Adherence is above 1).

**Edit keeps its own Steps, Adherence and LoRAs.** Switching between Repaint and Edit swaps them. Edit starts at
30 steps and Adherence 4. At Adherence 1 an edit is twice as fast but follows the instructions less closely,
unless a fast LoRA made for that setting is on.

**Not used by Edit:** Change, painting an area, layouts, Variations, and the sampler settings under Advanced
options. They are hidden or greyed out while Edit is chosen.

## Speed and memory

**Edits are slower** to generate than a new image of the same size, because the model has to read the original
image as well as make the new one. At 30 steps and Adherence 4, a 1280 × 1088 edit takes about 12 minutes on a
Mac Studio (M3 Ultra).

**Every image adds time.** Each reference image costs about as much as the image being edited, and so does the
copy with boxes. A 1136 × 1600 edit with areas takes about 24 minutes. Small edits are quicker, because their
images are read small too.

**The first edit after starting Blokjutsu** also loads the editing model, which takes a while before the first
step. Editing and generating use different models (about 58 GB and 30 GB). On Macs with about 128 GB of memory
or more, both stay loaded. With less, or with **Low memory** on, switching between Edit and the rest takes a
little while each time.

Each edit records its instructions, the images it used and its settings. **Reuse Settings** puts them back.

## Fast editing LoRAs

**LoRAs made for Qwen-Image-Edit-2511** can be added to your LoRA library as usual. **Choose LoRAs…** shows them
while Edit is chosen. Lightning LoRAs (such as `lightx2v/Qwen-Image-Edit-2511-Lightning`) make an edit in 4 steps
at Adherence 1, many times faster. If the LoRA's page doesn't give its settings, type `4 steps, adherence 1` as
its **Settings**, then click **Use Its Settings**. See [Fast LoRAs](loras.md#fast-loras-and-their-settings).
