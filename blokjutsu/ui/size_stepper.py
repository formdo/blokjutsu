"""The size stepper beside Aspect: the current size's megapixels with the Mac's up/down arrows, stepping through
the listed sizes of the current shape (or the upscaling sizes of a shape that isn't listed). Arrow keys and
scrolling step too; the width and height boxes show the size itself."""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QValidator
from PySide6.QtWidgets import QAbstractSpinBox, QSizePolicy


class SizeStepper(QAbstractSpinBox):
    sizeChosen = Signal(int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.lineEdit().setReadOnly(True)
        self.setButtonSymbols(QAbstractSpinBox.UpDownArrows)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setToolTip("Bigger or smaller, keeping the shape: the arrows, ↑ and ↓, or scrolling")
        self.entries, self.current = [], (0, 0)

    def set_sizes(self, entries, current):
        """entries: (width, height, label), smallest first; current: the size shown now."""
        self.entries, self.current = list(entries), current
        labels = {(w, h): text for w, h, text in self.entries}
        from .. import sizes as S
        self.lineEdit().setText(labels.get(current) or S.label(*current))
        self.update()

    def _area(self, size):
        return size[0] * size[1]

    def _larger(self):
        return [e for e in self.entries if self._area(e) > self._area(self.current)]

    def _smaller(self):
        return [e for e in self.entries if self._area(e) < self._area(self.current)]

    def stepEnabled(self):
        flags = QAbstractSpinBox.StepNone
        if self._larger():
            flags |= QAbstractSpinBox.StepUpEnabled
        if self._smaller():
            flags |= QAbstractSpinBox.StepDownEnabled
        return flags

    def stepBy(self, steps):
        options = self._larger() if steps > 0 else self._smaller()[::-1]
        if options:
            w, h, _ = options[min(abs(steps), len(options)) - 1]
            self.sizeChosen.emit(w, h)

    def validate(self, text, pos):
        return QValidator.Acceptable, text, pos

    def sizeHint(self):
        hint = super().sizeHint()
        widest = max((self.fontMetrics().horizontalAdvance(text) for *_, text in self.entries), default=60)
        return QSize(max(hint.width(), widest + 48), hint.height())

    def minimumSizeHint(self):
        return self.sizeHint()

    def focusInEvent(self, event):
        super().focusInEvent(event)
        self.lineEdit().deselect()

    def mousePressEvent(self, event):
        super().mousePressEvent(event)
        self.lineEdit().deselect()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key_PageUp, Qt.Key_PageDown):
            self.stepBy(3 if event.key() == Qt.Key_PageUp else -3)
            return
        super().keyPressEvent(event)
