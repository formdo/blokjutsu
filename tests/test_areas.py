import numpy as np
from PIL import Image

from blokjutsu import areas as A


def picture(w=384, h=256, seed=0):
    rng = np.random.default_rng(seed)
    small = rng.integers(0, 255, (h // 8, w // 8, 3), dtype=np.uint8)
    return Image.fromarray(small).resize((w, h), Image.BICUBIC)


def test_round_trip_and_bad_entries():
    areas = [{"box": [0.1, 0.2, 0.4, 0.6], "text": "remove the phone"}]
    assert A.loads(A.dumps(areas)) == areas
    assert A.loads('[{"box": [0.5, 0.5, 0.2, 0.9], "text": "x"}, {"text": "no box"}, 3]') == []
    assert A.dumps([]) == "" and A.loads("") == []


def test_instruction_names_boxes_by_colour_and_number():
    areas = [{"box": [0, 0, 0.5, 0.5], "text": "remove the phone and its tripod."},
             {"box": [0.5, 0, 1, 0.5], "text": "change the basketball to a soccer ball"}]
    text = A.instruction(areas)
    assert text.startswith("Picture 2 is a copy of picture 1 with 2 areas marked. Edit picture 1: ")
    assert "red box 1, remove the phone and its tripod; in the area marked by blue box 2, change" in text
    assert text.endswith("Do not draw any boxes or numbers.")
    assert A.prompt_with(areas, "  make it dusk ").endswith("numbers. make it dusk")
    assert A.prompt_with([], "make it dusk") == "make it dusk" and A.instruction([]) == ""


def test_marks_are_drawn_in_the_area_colours():
    image = Image.new("RGB", (1536, 1024), (128, 128, 128))
    marked = A.draw_marks(image, [{"box": [0.45, 0.47, 0.62, 1.0], "text": ""}])
    x1, y1, x2, y2 = A.pixel_box([0.45, 0.47, 0.62, 1.0], 1536, 1024)
    assert marked.getpixel((x1 + 100, y1 + 2)) == (230, 30, 30)         # the outline
    assert marked.getpixel((x1 + 100, y1 + 100)) == (128, 128, 128)     # inside is left alone
    assert image.getpixel((x1 + 100, y1 + 2)) == (128, 128, 128)        # the original is untouched


def test_shift_is_measured_and_undone():
    original = picture()
    edited = Image.new("RGB", original.size)
    edited.paste(original, (6, -4))                  # the edit moved everything 6 right and 4 up
    assert A.shift_between(original, edited) == (6, -4)
    areas = [{"box": [0.4, 0.4, 0.6, 0.6], "text": ""}]
    result, shift = A.keep_rest(original, edited, areas)
    assert shift == (6, -4)
    a, b = np.asarray(result, dtype=float), np.asarray(original, dtype=float)
    assert np.abs(a - b).mean() < 2                  # outside the area: the original; inside: realigned edit


def test_keep_rest_changes_only_the_areas():
    original, edited = picture(seed=1), picture(seed=2)
    areas = [{"box": [0.25, 0.25, 0.5, 0.5], "text": ""}]
    result, _ = A.keep_rest(original, edited, areas)
    r, o, e = (np.asarray(x, dtype=float) for x in (result, original, edited))
    assert np.array_equal(r[:40, :40], o[:40, :40])                    # far from the area: untouched
    assert np.abs(r[96:120, 120:180] - e[96:120, 120:180]).mean() < 1  # deep inside: the edit
    assert A.keep_rest(original, edited.resize((300, 300)), areas)[1] is None     # other shape: no pasting


def test_added_margins_are_described_and_pasted():
    text = A.instruction([], (0.2, 0, 0.1, 0))
    assert text == ("The left and right edges are blurred extensions of picture 1: fill them in so the scene "
                    "continues naturally. Keep everything else in picture 1 exactly as it is.")
    both = A.instruction([{"box": [0.4, 0.4, 0.6, 0.6], "text": "remove the sign"}], (0, 0.25, 0, 0))
    assert "red box 1, remove the sign. The top edge is a blurred extension" in both
    assert both.endswith("Do not draw any boxes or numbers.")
    assert [a["box"] for a in A.margin_areas((0.2, 0, 0, 0.1))] == [[0, 0, 0.2, 1], [0, 0.9, 1, 1]]


def test_added_margins_in_params(tmp_path):
    import json
    from blokjutsu import params as P
    Image.new("RGB", (64, 48)).save(tmp_path / "a.png")
    p = P.Params(prompt="", model=P.DEFAULT_EDIT_MODEL, init_image=str(tmp_path / "a.png"),
                 added=json.dumps([0.25, 0.0, 0.0, 0.0]), keep_rest=True)
    P.validate(p)
    assert P.edit_prompt(p).startswith("The left edge is a blurred extension of picture 1")
    assert P.from_record(P.to_record(p)) == p


def test_tags_sit_outside_and_are_not_pasted_back():
    area = {"box": [0.4, 0.4, 0.6, 0.6], "text": "x"}
    (x1, y1, x2, y2), outside = A.tag_box(area, (1000, 800))
    assert outside and y2 < 320 and x2 < 400                 # above-left of the box at (400, 320)
    mask = A.area_mask([area], (1000, 800), soft=0)
    assert mask.getpixel(((x1 + x2) // 2, (y1 + y2) // 2)) == 0 and mask.getpixel((500, 400)) == 255
    assert not A.tag_box({"box": [0.4, 0.0, 0.6, 0.5], "text": ""}, (1000, 800))[1]   # at the top: inside
    assert A.instruction([area], marks=3).startswith("Picture 3 is a copy of picture 1")
