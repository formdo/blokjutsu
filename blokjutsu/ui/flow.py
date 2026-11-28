"""Layouts that give way as the controls panel narrows: a row whose groups wrap onto further lines, each line
starting under the first, and a grid of equal buttons that drops to fewer columns. Both report height-for-width,
so the form rows they sit in grow taller instead of wider."""
from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, QSize, Qt
from PySide6.QtWidgets import QHBoxLayout, QLayout, QSizePolicy, QWidget


class _Items(QLayout):
    def __init__(self, parent=None, spacing=6, line_spacing=8):
        super().__init__(parent)
        self.setContentsMargins(0, 0, 0, 0)
        self._items, self.gap, self.line_gap = [], spacing, line_spacing

    def addItem(self, item):
        self._items.append(item)

    def count(self):
        return len(self._items)

    def itemAt(self, index):
        return self._items[index] if 0 <= index < len(self._items) else None

    def takeAt(self, index):
        return self._items.pop(index) if 0 <= index < len(self._items) else None

    def expandingDirections(self):
        return Qt.Orientation(0)

    def hasHeightForWidth(self):
        return True

    def heightForWidth(self, width):
        return self._arrange(QRect(0, 0, width, 0), apply=False)

    def setGeometry(self, rect):
        super().setGeometry(rect)
        self._arrange(rect, apply=True)

    def visible(self):
        return [item for item in self._items if not item.isEmpty()]


def width_of(item):
    return max(item.minimumSize().width(), min(item.sizeHint().width(), item.maximumSize().width()))


def expands(item):
    return bool(item.expandingDirections() & Qt.Horizontal)


class FlowLayout(_Items):
    """Items left to right, wrapping when the next doesn't fit. On each line, items that expand share the spare
    width; the others keep their natural width. Items in a line are centred vertically (or bottom-aligned)."""

    def __init__(self, parent=None, spacing=6, line_spacing=8, bottom=False):
        super().__init__(parent, spacing, line_spacing)
        self.bottom = bottom

    def sizeHint(self):
        items = self.visible()
        width = sum(width_of(i) for i in items) + self.gap * max(0, len(items) - 1)
        return QSize(width, max((i.sizeHint().height() for i in items), default=0))

    def minimumSize(self):
        items = self.visible()
        return QSize(max((width_of(i) for i in items), default=0),
                     max((i.minimumSize().height() for i in items), default=0))

    def lines(self, width):
        lines, line, used = [], [], 0
        for item in self.visible():
            w = width_of(item)
            if line and used + self.gap + w > width:
                lines.append(line)
                line, used = [], 0
            used += (self.gap if line else 0) + w
            line.append(item)
        return lines + [line] if line else lines

    def _arrange(self, rect, apply):
        y = rect.y()
        for line in self.lines(rect.width()):
            height = max(i.sizeHint().height() for i in line)
            spare = rect.width() - sum(width_of(i) for i in line) - self.gap * (len(line) - 1)
            growing = [i for i in line if expands(i)]
            share = max(0, spare) // len(growing) if growing else 0
            x = rect.x()
            for item in line:
                w = width_of(item) + (share if item in growing else 0)
                h = min(item.sizeHint().height(), height)
                if apply:
                    top = y + (height - h if self.bottom else (height - h) // 2)
                    item.setGeometry(QRect(QPoint(x, top), QSize(w, h)))
                x += w + self.gap
            y += height + self.line_gap
        return max(0, y - rect.y() - self.line_gap) if self.count() else 0


class ColumnsLayout(_Items):
    """Equal-width cells, `columns` to a row while the widest item fits, else fewer, down to one."""

    def __init__(self, parent=None, columns=2, spacing=8, line_spacing=8):
        super().__init__(parent, spacing, line_spacing)
        self.columns = columns

    def _fit(self, width):
        widest = max((width_of(i) for i in self.visible()), default=0)
        for n in range(self.columns, 1, -1):
            if n * widest + (n - 1) * self.gap <= width:
                return n
        return 1

    def sizeHint(self):
        items = self.visible()
        widest = max((width_of(i) for i in items), default=0)
        n = min(self.columns, len(items)) or 1
        rows = -(-len(items) // n)
        return QSize(n * widest + (n - 1) * self.gap, self._row_height() * rows + self.line_gap * (rows - 1))

    def minimumSize(self):
        return QSize(max((width_of(i) for i in self.visible()), default=0), self._row_height())

    def _row_height(self):
        return max((i.sizeHint().height() for i in self.visible()), default=0)

    def _arrange(self, rect, apply):
        items = self.visible()
        if not items:
            return 0
        n = self._fit(rect.width())
        cell = (rect.width() - (n - 1) * self.gap) // n
        height = self._row_height()
        for k, item in enumerate(items):
            row, col = divmod(k, n)
            if apply:
                item.setGeometry(QRect(rect.x() + col * (cell + self.gap), rect.y() + row * (height + self.line_gap),
                                       cell, height))
        rows = -(-len(items) // n)
        return rows * height + (rows - 1) * self.line_gap


def group(*parts, spacing=6, expanding=False):
    """Widgets that stay together on one line of a flow (ints are spacing)."""
    widget = QWidget()
    row = QHBoxLayout(widget)
    row.setContentsMargins(0, 0, 0, 0)
    row.setSpacing(spacing)
    for part in parts:
        row.addSpacing(part) if isinstance(part, int) else row.addWidget(part)
    if expanding:
        row.addStretch(1)
    widget.setSizePolicy(QSizePolicy.Expanding if expanding else QSizePolicy.Fixed, QSizePolicy.Fixed)
    return widget


def flow(*parts, spacing=6, line_spacing=8, bottom=False):
    """A widget holding a FlowLayout of the given widgets."""
    widget = QWidget()
    layout = FlowLayout(widget, spacing, line_spacing, bottom)
    for part in parts:
        layout.addWidget(part)
    return widget


def columns(*widgets, count=2, spacing=8, line_spacing=8):
    widget = QWidget()
    layout = ColumnsLayout(widget, count, spacing, line_spacing)
    for w in widgets:
        layout.addWidget(w)
    return widget
