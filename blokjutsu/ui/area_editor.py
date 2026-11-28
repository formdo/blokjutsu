"""Select areas to edit: boxes drawn on the picture, each numbered in its colour and given its own instruction,
and the picture's frame, extended (outpainting) or cropped on any side. Drawing, moving, resizing and snapping work
as in the layout editor, whose canvas this reuses; the frame works as in Repaint's area editor."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QImageReader, QPainter, QPalette, QPen
from PySide6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QListWidget, QPlainTextEdit, QPushButton, QSpinBox, QVBoxLayout, QWidget,
)

from .. import areas as A
from .. import img2img as I
from .. import sizes as S
from .layout_editor import Canvas, MIN_SIDE, stacked
from .mask_editor import MARGIN_STEP, MAX_MARGIN, to_qimage, work_image
from .theme import medium

PLACEHOLDER = "What to do here: remove it, make it red, replace it with a bicycle…"


def picture_size(path):
    reader = QImageReader(path)
    reader.setAutoTransform(True)
    size = reader.size()
    return (size.width(), size.height()) if size.isValid() else (1024, 1024)


class AreaCanvas(Canvas):
    """The layout canvas over the picture, with areas drawn as the edit model will see them. The page is the new
    frame; the picture sits at `offset` in it, so added margins show as empty space and cropped parts fall
    outside."""

    def __init__(self, draft, backdrop, parent=None):
        super().__init__(draft, backdrop, parent)
        self.offset = (0, 0)
        self.picture_size = (draft["width"], draft["height"])
        self.setMinimumSize(560, 400)

    def add(self, box, label="object"):
        if len(self.items) < A.MAX_AREAS:
            super().add(box, label)

    def paintEvent(self, _):
        p = QPainter(self)
        try:
            p.setRenderHint(QPainter.Antialiasing)
            page = self.to_view((0, 0, self.draft["width"], self.draft["height"]))
            p.fillRect(page, QColor(128, 128, 128, 60))
            if self.backdrop is not None and not self.backdrop.isNull():
                (x, y), (w, h) = self.offset, self.picture_size
                p.save()
                p.setClipRect(page)
                p.drawImage(self.to_view((x, y, x + w, y + h)), self.backdrop)
                p.restore()
            p.setPen(QPen(self.palette().color(QPalette.Mid), 1, Qt.DashLine))
            p.setBrush(Qt.NoBrush)
            p.drawRect(page)
            font = QFont(p.font())
            font.setBold(True)
            p.setFont(font)
            tag = 22
            for i, it in enumerate(self.items):
                color = QColor(*A.color_rgb(i))
                rect = self.to_view(it["bbox"])
                p.setBrush(Qt.NoBrush)
                p.setPen(QPen(color, 3.5 if i == self.current else 2.5))
                p.drawRect(rect)
                badge = QRectF(rect.left(), rect.top(), min(tag, rect.width()), min(tag, rect.height()))
                p.fillRect(badge, color)
                p.setPen(QColor("white"))
                p.drawText(badge, int(Qt.AlignCenter), str(i + 1))
            if 0 <= self.current < len(self.items):
                p.setPen(QPen(QColor(*A.color_rgb(self.current)), 1))
                p.setBrush(self.palette().color(QPalette.Base))
                for rect in self.handle_rects(self.items[self.current]["bbox"]).values():
                    p.drawRect(rect)
            if self.rubber:
                p.setBrush(Qt.NoBrush)
                p.setPen(QPen(QColor(*A.color_rgb(len(self.items))), 2, Qt.DashLine))
                p.drawRect(self.to_view(self.rubber))
        finally:
            p.end()


class AreaEditor(QDialog):
    """Edits a copy of the areas and the frame. After Done (accept): `areas`, as fractions of the new picture;
    `new_picture`, the path of the extended or cropped picture (None if the frame is unchanged); and `added`, the
    added margins as fractions of the new picture (left, top, right, bottom)."""

    def __init__(self, picture, areas, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Areas to Edit")
        self.setSizeGripEnabled(True)
        self.base = work_image(picture)              # upright, at most about 2 MP, as Edit will use it
        w, h = self.base.size
        self.draft = {"width": w, "height": h, "items": [
            {"label": "object", "caption": a["text"], "bbox": list(A.pixel_box(a["box"], w, h))} for a in areas]}
        self.areas, self.new_picture, self.added, self.margins = list(areas), None, (0, 0, 0, 0), [0, 0, 0, 0]
        self.canvas = AreaCanvas(self.draft, to_qimage(self.base))
        self.canvas.selected.connect(self._show)
        self.canvas.changed.connect(self._refresh)

        self.list = QListWidget(objectName="boxList")
        self.list.currentRowChanged.connect(lambda i: i != self.canvas.current and self.canvas.select(i))
        self.text = QPlainTextEdit(placeholderText=PLACEHOLDER)
        self.text.textChanged.connect(self._text_changed)
        self.delete = QPushButton("Delete Selected Area", objectName="destructive")
        self.delete.setProperty("card", True)
        self.delete.clicked.connect(lambda: self.canvas.remove(self.canvas.current))
        hint = QLabel("Drag on the picture to draw an area (up to six); drag an area to move it, or its handles "
                      "to resize it. Each area gets its own instruction; the prompt can add anything else.")
        hint.setWordWrap(True)
        hint.setForegroundRole(QPalette.PlaceholderText)
        side = QVBoxLayout()
        side.addWidget(medium(QLabel("Areas")))
        side.addWidget(self.list, 1)
        side.addLayout(stacked("Instruction for the selected area", self.text, 96))
        side.addWidget(self.delete, 0, Qt.AlignRight)
        side.addWidget(hint)
        panel = QWidget()
        panel.setLayout(side)
        panel.setFixedWidth(300)

        self.margin_boxes = []
        frame = QHBoxLayout()
        frame.setSpacing(6)
        frame.addWidget(QLabel("Extend (+) or crop (−):"))
        for name in ("Left", "Top", "Right", "Bottom"):
            box = QSpinBox(minimum=-4096, maximum=MAX_MARGIN, singleStep=MARGIN_STEP, suffix=" px")
            box.setToolTip("Positive adds space on this side for the edit to fill in; negative crops it off")
            box.valueChanged.connect(self._margins_changed)
            self.margin_boxes.append(box)
            frame.addSpacing(10)
            frame.addWidget(QLabel(name))
            frame.addWidget(box)
        frame.addStretch(1)
        self.info = QLabel()
        self.info.setForegroundRole(QPalette.PlaceholderText)

        clear = QPushButton("Clear All")
        clear.setAutoDefault(False)
        clear.clicked.connect(self._clear)
        cancel = QPushButton("Cancel")
        cancel.setAutoDefault(False)
        cancel.clicked.connect(self.reject)
        done = QPushButton("Done", objectName="primary")
        done.setDefault(True)
        done.clicked.connect(self._done)
        buttons = QHBoxLayout()
        buttons.addWidget(clear)
        buttons.addStretch(1)
        buttons.addWidget(cancel)
        buttons.addWidget(done)

        middle = QHBoxLayout()
        middle.addWidget(self.canvas, 1)
        middle.addWidget(panel)
        buttons.insertWidget(1, self.info, 1)
        layout = QVBoxLayout(self)
        layout.addLayout(frame)
        layout.addLayout(middle, 1)
        layout.addLayout(buttons)
        self.resize(1100, 720)
        self._refresh()
        self._show_frame()
        self.canvas.select(0 if self.draft["items"] else -1)

    def _margins_changed(self):
        """A new frame: the page grows or shrinks, and the picture and boxes move with its left and top edges."""
        w, h = self.base.size
        new = [16 * round(b.value() / 16) for b in self.margin_boxes]
        new[0], new[1] = max(new[0], MIN_SIDE * 8 - w), max(new[1], MIN_SIDE * 8 - h)
        dx, dy = new[0] - self.margins[0], new[1] - self.margins[1]
        self.margins = new
        self.draft["width"], self.draft["height"] = w + new[0] + new[2], h + new[1] + new[3]
        for it in self.draft["items"]:
            x1, y1, x2, y2 = it["bbox"]
            it["bbox"] = [x1 + dx, y1 + dy, x2 + dx, y2 + dy]
        for i, it in enumerate(self.draft["items"]):
            self.canvas.set_box(i, it["bbox"])
        self.canvas.offset, self.canvas.picture_size = (new[0], new[1]), (w, h)
        self.canvas.update()
        self._show_frame()

    def _show_frame(self):
        w, h = I.fit_size(self.draft["width"], self.draft["height"])
        parts = [f"Picture {w} × {h} · {S.ratio_label(w, h)} · {w * h / 1e6:.1f} MP"]
        if any(m > 0 for m in self.margins):
            parts.append("the added space will be filled in")
        if any(m < 0 for m in self.margins):
            parts.append("cropped")
        self.info.setText(" · ".join(parts))

    def _refresh(self):
        current = self.canvas.current
        self.list.blockSignals(True)
        self.list.clear()
        for i, it in enumerate(self.draft["items"]):
            text = it["caption"].strip() or "(no instruction yet)"
            self.list.addItem(f"{i + 1} · {A.color_name(i)}: {text[:48]}{'…' if len(text) > 48 else ''}")
        self.list.setCurrentRow(current)
        self.list.blockSignals(False)

    def _show(self, index):
        has = 0 <= index < len(self.draft["items"])
        self.text.blockSignals(True)
        self.text.setPlainText(self.draft["items"][index]["caption"] if has else "")
        self.text.blockSignals(False)
        self.text.setEnabled(has)
        self.delete.setEnabled(has)
        self._refresh()
        self._mark_missing()
        drawn = len(self.draft["items"]) > getattr(self, "_known", len(self.draft["items"]))
        self._known = len(self.draft["items"])
        if has and drawn:
            self.text.setFocus()           # a new area: type its instruction; otherwise the picture keeps the keys
                                           # (Delete removes the selected area, arrows move it)

    def _text_changed(self):
        i = self.canvas.current
        if 0 <= i < len(self.draft["items"]):
            self.draft["items"][i]["caption"] = self.text.toPlainText()
            self._refresh()
            self._mark_missing()

    def _mark_missing(self):
        """The selected area's instruction, tinted while empty, as in the layout editor (Done still works: it
        can be written later, or the prompt can say it)."""
        i = self.canvas.current
        missing = 0 <= i < len(self.draft["items"]) and not self.draft["items"][i]["caption"].strip()
        if self.text.property("missing") != missing:
            self.text.setProperty("missing", missing)
            self.text.style().unpolish(self.text)
            self.text.style().polish(self.text)

    def _clear(self):
        self.draft["items"].clear()
        self.canvas.select(-1)
        self.canvas.changed.emit()

    def _done(self):
        w, h = self.draft["width"], self.draft["height"]
        if any(self.margins):
            import uuid

            from ..settings import app_home
            canvas, _ = I.reframe(self.base, *self.margins)
            size = I.fit_size(*canvas.size)
            if size != canvas.size:
                canvas = I.cover(canvas, *size)
            folder = app_home() / "work"
            folder.mkdir(parents=True, exist_ok=True)
            self.new_picture = str(folder / f"{uuid.uuid4().hex[:12]}-input.png")
            canvas.save(self.new_picture)
            self.added = tuple(max(0, m) / side for m, side in zip(self.margins, (w, h, w, h)))
        inside = [(it, [max(0, it["bbox"][0]), max(0, it["bbox"][1]), min(w, it["bbox"][2]), min(h, it["bbox"][3])])
                  for it in self.draft["items"]]          # cropping can leave boxes partly outside
        self.areas = [{"box": [x1 / w, y1 / h, x2 / w, y2 / h], "text": " ".join(it["caption"].split())}
                      for it, (x1, y1, x2, y2) in inside if x2 - x1 >= MIN_SIDE and y2 - y1 >= MIN_SIDE]
        self.accept()
