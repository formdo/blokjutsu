"""Areas to edit: numbered, coloured boxes on the picture being edited, each with its own instruction.

The edit model is shown where to work, not told in coordinates: Blokjutsu draws the boxes on a copy of the picture
and sends that copy as picture 2, with the clean picture as picture 1 and an instruction naming each box by colour
and number ("in the area marked by red box 1, …"). Tested against drawing the boxes on picture 1 itself, this
redrew about half as much outside the boxes and did not move the picture.

With keep_rest, only the boxed areas (a little enlarged, with soft edges) of the edited picture are pasted onto the
original, after undoing the few pixels the edit may have shifted the picture by, so the rest is unchanged.

Boxes are stored as fractions of the picture, (x1, y1, x2, y2) in [0, 1], so they survive a change of size.
"""
from __future__ import annotations

import json

COLORS = (("red", (230, 30, 30)), ("blue", (30, 90, 235)), ("green", (20, 150, 60)),
          ("magenta", (200, 40, 200)), ("orange", (240, 130, 0)), ("cyan", (0, 160, 185)))
MAX_AREAS = len(COLORS)


def loads(text):
    """[{'box': [x1, y1, x2, y2], 'text': str}] from JSON; malformed entries are dropped."""
    try:
        value = json.loads(text) if text else []
    except ValueError:
        return []
    out = []
    for a in value if isinstance(value, list) else []:
        box = a.get("box") if isinstance(a, dict) else None
        if (isinstance(box, list) and len(box) == 4 and all(isinstance(v, (int, float)) for v in box)
                and box[0] < box[2] and box[1] < box[3]):
            out.append({"box": [float(v) for v in box], "text": str(a.get("text", "")).strip()})
    return out[:MAX_AREAS]


def dumps(areas):
    return json.dumps([{"box": [round(v, 5) for v in a["box"]], "text": a["text"]} for a in areas],
                      ensure_ascii=False, separators=(",", ":")) if areas else ""


def color_name(i):
    return COLORS[i % len(COLORS)][0]


def color_rgb(i):
    return COLORS[i % len(COLORS)][1]


SIDES = ("left", "top", "right", "bottom")


def added_sides(added):
    return [side for side, m in zip(SIDES, added or ()) if m > 0]


def instruction(areas, added=None, marks=2):
    """What is sent before the prompt for these areas and any added margins (shown, read-only, under the prompt);
    '' for neither. `marks` is the number of the marked copy: it comes after the reference pictures, so theirs stay
    2 and 3 whether or not there are areas."""
    sides = added_sides(added)
    if not areas and not sides:
        return ""
    sentences = []
    if areas:
        parts = [f"in the area marked by {color_name(i)} box {i + 1}, "
                 f"{a['text'].rstrip('.') or 'make the change below'}" for i, a in enumerate(areas)]
        marked = "an area" if len(areas) == 1 else f"{len(areas)} areas"
        sentences.append(f"Picture {marks} is a copy of picture 1 with {marked} marked. Edit picture 1: "
                         + "; ".join(parts) + ".")
    if sides:
        where = sides[0] if len(sides) == 1 else ", ".join(sides[:-1]) + " and " + sides[-1]
        edges = "edge is a blurred extension" if len(sides) == 1 else "edges are blurred extensions"
        sentences.append(f"The {where} {edges} of picture 1: fill {'it' if len(sides) == 1 else 'them'} in so the "
                         "scene continues naturally.")
    sentences.append("Keep everything else in picture 1 exactly as it is.")
    if areas:
        sentences.append("Do not draw any boxes or numbers.")
    return " ".join(sentences)


def prompt_with(areas, prompt, added=None, marks=2):
    """The full prompt the edit model reads: the areas' (and margins') instruction, then the typed prompt."""
    return " ".join(t for t in (instruction(areas, added, marks), prompt.strip()) if t)


def margin_areas(added):
    """The added margins as boxes (fractions), for pasting them from the edit like areas."""
    l, t, r, b = added or (0, 0, 0, 0)
    boxes = [[0, 0, l, 1], [0, 0, 1, t], [1 - r, 0, 1, 1], [0, 1 - b, 1, 1]]
    return [{"box": box, "text": ""} for box, m in zip(boxes, (l, t, r, b)) if m > 0]


def pixel_box(box, width, height):
    x1, y1, x2, y2 = box
    return (round(x1 * width), round(y1 * height), round(x2 * width), round(y2 * height))


def mark_sizes(size):
    """(outline width, tag side) in pixels for a picture of this size (8 px outlines on a 1536-px picture)."""
    longest = max(size)
    return max(3, round(longest / 192)), max(16, round(longest / 27))


def tag_box(area, size):
    """Where an area's number tag goes: just outside its top-left corner, or just above it, so that an edit that
    copies the tag puts it outside what Change only the selected areas pastes back; inside the corner only when
    the area touches the picture's top. Returns (box, outside)."""
    width, tag = mark_sizes(size)
    x1, y1, _, _ = pixel_box(area["box"], *size)
    top = y1 - width - tag
    if top >= 0:
        left = x1 - width - tag if x1 - width - tag >= 0 else x1
        return (left, top, left + tag, top + tag), True
    return (x1, y1, x1 + tag, y1 + tag), False


def draw_marks(image, areas):
    """A copy of the picture with each area outlined in its colour and numbered in a filled tag by its top left."""
    from PIL import ImageDraw, ImageFont

    marked = image.convert("RGB").copy()
    draw = ImageDraw.Draw(marked)
    width, tag = mark_sizes(marked.size)
    try:
        font = ImageFont.load_default(size=round(tag * 0.78))
    except TypeError:                      # Pillow before 10.1
        font = ImageFont.load_default()
    for i, a in enumerate(areas):
        x1, y1, x2, y2 = pixel_box(a["box"], *marked.size)
        rgb = color_rgb(i)
        draw.rectangle((x1, y1, x2, y2), outline=rgb, width=width)
        (tx1, ty1, tx2, ty2), _ = tag_box(a, marked.size)
        draw.rectangle((tx1, ty1, tx2, ty2), fill=rgb)
        draw.text(((tx1 + tx2) / 2, (ty1 + ty2) / 2), str(i + 1), fill="white", font=font, anchor="mm")
    return marked


def shift_between(original, edited, side=1024, most=0.03):
    """(dx, dy) in the edited picture's pixels such that edited(x, y) ≈ original(x − dx, y − dy), from phase
    correlation of small grey copies. (0, 0) if there is no clear peak, or if it is further than `most` of the
    picture's size: an edit moves a picture by a few pixels, so a larger shift is a false match."""
    import numpy as np

    w, h = edited.size
    scale = side / max(w, h)
    size = (max(8, round(w * scale)), max(8, round(h * scale)))
    a = np.asarray(original.convert("L").resize(size), dtype=np.float64)
    b = np.asarray(edited.convert("L").resize(size), dtype=np.float64)
    fa, fb = np.fft.fft2(a - a.mean()), np.fft.fft2(b - b.mean())
    cross = fb * np.conj(fa)
    r = np.fft.ifft2(cross / np.maximum(np.abs(cross), 1e-12)).real
    y, x = np.unravel_index(int(r.argmax()), r.shape)
    if r.max() < 4 * r.std():
        return 0, 0
    y = y - size[1] if y > size[1] // 2 else y
    x = x - size[0] if x > size[0] // 2 else x
    if abs(x) > most * size[0] or abs(y) > most * size[1]:
        return 0, 0
    return round(x / scale), round(y / scale)


def area_mask(areas, size, grow=0.06, soft=0.5):
    """A greyscale mask: white over each area, enlarged by `grow` of its size (at least 8 px), with soft edges."""
    from PIL import Image, ImageDraw, ImageFilter

    width, height = size
    mask = Image.new("L", size, 0)
    draw = ImageDraw.Draw(mask)
    margins = []
    for a in areas:
        x1, y1, x2, y2 = pixel_box(a["box"], width, height)
        m = max(8, round(grow * max(x2 - x1, y2 - y1)))
        margins.append(m)
        draw.rectangle((x1 - m, y1 - m, x2 + m, y2 + m), fill=255)
    for a in areas:                        # never paste back a number tag the edit may have copied
        box, outside = tag_box(a, size)
        if outside and a.get("text") is not None:
            w, _ = mark_sizes(size)
            draw.rectangle((box[0] - w, box[1] - w, box[2] + w, box[3] + w), fill=0)
    if margins:
        mask = mask.filter(ImageFilter.GaussianBlur(max(2, soft * min(margins))))
    return mask


def keep_rest(original, edited, areas):
    """The original with only the edited areas pasted in, the edit first moved back by the shift it introduced.
    Returns (picture, shift), or (edited, None) if the two pictures aren't the same shape."""
    from PIL import Image

    w, h = edited.size
    ow, oh = original.size
    if abs(ow / oh - w / h) > 0.01:
        return edited, None
    base = original.convert("RGB").resize((w, h), Image.LANCZOS) if (ow, oh) != (w, h) else original.convert("RGB")
    dx, dy = shift_between(base, edited)
    aligned = edited.convert("RGB").copy()
    if dx or dy:
        aligned.paste(edited.convert("RGB"), (-dx, -dy))
    return Image.composite(aligned, base, area_mask(areas, (w, h))), (dx, dy)
