"""The divider between the controls and the pictures: a hairline with a small tab in its middle. Drag anywhere
on it to resize; click the tab to fold the controls away or bring them back, its arrow pointing the way they
will go. With the controls folded away the divider stays at the window's left edge, tab and all."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRect, Qt
from PySide6.QtGui import QColor, QPainter, QPalette, QPen
from PySide6.QtWidgets import QSplitter, QSplitterHandle

WIDTH = 10
TAB = 40          # px: the tab's height


def blend(a, b, t):
    return QColor(*(round(x + (y - x) * t) for x, y in zip(a.getRgb()[:3], b.getRgb()[:3])))


class PanelHandle(QSplitterHandle):
    def __init__(self, orientation, splitter):
        super().__init__(orientation, splitter)
        self.setMouseTracking(True)
        self._pressed_tab = False

    def tab(self):
        return QRect(0, (self.height() - TAB) // 2, self.width(), TAB)

    def folded(self):
        return self.splitter().sizes()[0] == 0

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        window, text = self.palette().color(QPalette.Window), self.palette().color(QPalette.WindowText)
        line = blend(window, text, 0.14)
        x = self.width() / 2
        p.setPen(QPen(line, 1))
        p.drawLine(QPointF(x, 0), QPointF(x, self.height()))
        tab = self.tab().adjusted(1, 0, -1, 0)
        p.setPen(QPen(line, 1))
        p.setBrush(blend(window, text, 0.06))
        p.drawRoundedRect(tab, 4, 4)
        pen = QPen(blend(window, text, 0.6), 1.4)
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        p.setPen(pen)
        c, s = tab.center(), 2.5
        d = 1 if self.folded() else -1              # › to bring the controls out, ‹ to fold them away
        p.drawPolyline([QPointF(c.x() - d * s / 2, c.y() - s * 1.4), QPointF(c.x() + d * s / 2 + 0.5, c.y()),
                        QPointF(c.x() - d * s / 2, c.y() + s * 1.4)])
        p.setPen(Qt.NoPen)
        p.setBrush(blend(window, text, 0.35))
        for side in (-1, 1):                         # grip dots above and below the tab
            for k in range(3):
                y = c.y() + side * (TAB / 2 + 10 + 6 * k)
                p.drawEllipse(QPointF(x, y), 1.1, 1.1)

    def mouseMoveEvent(self, event):
        if not (event.buttons() & Qt.LeftButton):
            on_tab = self.tab().contains(event.position().toPoint())
            self.setCursor(Qt.PointingHandCursor if on_tab else Qt.SplitHCursor)
        if not self._pressed_tab:
            super().mouseMoveEvent(event)

    def mousePressEvent(self, event):
        self._pressed_tab = event.button() == Qt.LeftButton and self.tab().contains(event.position().toPoint())
        if not self._pressed_tab:
            super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        if self._pressed_tab:
            self._pressed_tab = False
            if self.tab().contains(event.position().toPoint()) and self.splitter().on_tab:
                self.splitter().on_tab()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if self.splitter().on_tab:
            self.splitter().on_tab()


class PanelSplitter(QSplitter):
    """A splitter whose handle is a PanelHandle; on_tab is called when its tab is clicked."""

    def __init__(self, parent=None, width=440):
        super().__init__(parent, objectName="panelSplitter")
        self.on_tab = self.toggle
        self.unfolded_width = width
        self.setHandleWidth(WIDTH)
        self.splitterMoved.connect(lambda *_: self.handle(1).update())

    def folded(self):
        return self.sizes()[0] == 0

    def toggle(self):
        """Fold the first panel away, or bring it back at the width it had."""
        sizes = self.sizes()
        if sizes[0]:
            self.unfolded_width = sizes[0]
            self.setSizes([0, sum(sizes)])
        else:
            width = max(self.unfolded_width, self.widget(0).minimumWidth())
            self.setSizes([width, max(0, sum(sizes) - width)])
        self.handle(1).update()

    def addWidget(self, widget):
        super().addWidget(widget)
        self.setCollapsible(self.count() - 1, self.count() == 1)   # only the first panel folds away

    def createHandle(self):
        return PanelHandle(self.orientation(), self)
