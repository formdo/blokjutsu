"""Input-image well: shows a thumbnail, accepts dropped image files, opens a file chooser when clicked. Also a
drop target for more pictures, and a resizable window for looking at one."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QRectF, QSize, QSizeF, Qt, Signal
from PySide6.QtGui import QGuiApplication, QImageReader, QKeySequence, QPainter, QPalette, QPen, QPixmap, QShortcut
from PySide6.QtWidgets import QDialog, QFileDialog, QVBoxLayout, QWidget

IMAGE_FILTER = "Images (*.png *.jpg *.jpeg *.tif *.tiff *.webp *.bmp)"
SUFFIXES = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp", ".bmp"}


def dropped_image(event):
    """The first image file in a drag, or None."""
    for url in event.mimeData().urls():
        if url.isLocalFile() and Path(url.toLocalFile()).suffix.lower() in SUFFIXES:
            return url.toLocalFile()
    return None


def read_picture(path, limit=None):
    """A picture, upright (EXIF orientation), at most `limit` px on its longer side; a null pixmap if unreadable."""
    reader = QImageReader(path)
    reader.setAutoTransform(True)
    if limit:
        reader.setScaledSize(reader.size().scaled(QSize(limit, limit), Qt.KeepAspectRatio))
    return QPixmap.fromImage(reader.read())


class DropArea(QWidget):
    """A plain area that takes dropped image files (dropped(path) for each)."""
    dropped = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)

    def dragEnterEvent(self, event):
        if dropped_image(event):
            event.acceptProposedAction()

    def dropEvent(self, event):
        for url in event.mimeData().urls():
            if url.isLocalFile() and Path(url.toLocalFile()).suffix.lower() in SUFFIXES:
                self.dropped.emit(url.toLocalFile())
        event.acceptProposedAction()


class PictureView(QWidget):
    """A picture scaled to fit, keeping its shape."""

    def __init__(self, pixmap, parent=None):
        super().__init__(parent)
        self.pixmap = pixmap
        self.setMinimumSize(160, 120)

    def paintEvent(self, _):
        painter = QPainter(self)
        try:
            painter.setRenderHint(QPainter.SmoothPixmapTransform)
            if not self.pixmap.isNull():
                size = QSizeF(self.pixmap.size()).scaled(QSizeF(self.size()), Qt.KeepAspectRatio)
                target = QRectF(0, 0, size.width(), size.height())
                target.moveCenter(QRectF(self.rect()).center())
                painter.drawPixmap(target.toRect(), self.pixmap)
        finally:
            painter.end()


class PictureWindow(QDialog):
    """Look at a picture in a window of its own, resizable, without leaving Blokjutsu. Esc or ⌘W closes it."""

    def __init__(self, path, parent=None):
        super().__init__(parent)
        self.setWindowTitle(Path(path).name)
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.setSizeGripEnabled(True)
        pixmap = read_picture(path)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(PictureView(pixmap))
        QShortcut(QKeySequence.Close, self, self.close)
        screen = (parent.screen() if parent else QGuiApplication.primaryScreen()).availableGeometry()
        fit = QSizeF(pixmap.size() if not pixmap.isNull() else QSize(800, 600))
        fit = fit.scaled(QSizeF(screen.width() * 0.8, screen.height() * 0.8), Qt.KeepAspectRatio) \
            if fit.width() > screen.width() * 0.8 or fit.height() > screen.height() * 0.8 else fit
        self.resize(max(320, round(fit.width())), max(240, round(fit.height())))


def show_picture(path, parent=None):
    window = PictureWindow(path, parent)
    window.show()
    return window


def mask_overlay(path, alpha=0.45, size=600):
    """Mask file → translucent red QImage (alpha ∝ mask), at most `size` px."""
    import numpy as np
    from PIL import Image, ImageOps

    from PySide6.QtGui import QImage

    with Image.open(path) as mask:
        mask = ImageOps.exif_transpose(mask).convert("L")
        mask.thumbnail((size, size))
    a = np.asarray(mask, dtype=np.float32) * alpha
    rgba = np.zeros(a.shape + (4,), dtype=np.uint8)
    rgba[..., 0] = 230
    rgba[..., 1] = 40
    rgba[..., 2] = 40
    rgba[..., 3] = a.astype(np.uint8)
    h, w = a.shape
    return QImage(np.ascontiguousarray(rgba).data, w, h, 4 * w, QImage.Format_RGBA8888).copy()


EMPTY_HEIGHT, MAX_HEIGHT = 132, 440     # the box's height when empty, and at most when showing a tall picture


class ImageWell(QWidget):
    changed = Signal(str)          # path, or "" when cleared
    activated = Signal()           # clicked

    def __init__(self, parent=None, empty_height=EMPTY_HEIGHT, empty_text="Drop an image here\nor click to choose"):
        super().__init__(parent)
        self.path = ""
        self.pixmap = None
        self.overlay = None
        self.empty_height, self.empty_text = empty_height, empty_text
        self.setAcceptDrops(True)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedHeight(empty_height)

    def set_path(self, path):
        self.path = path or ""
        self.pixmap = None
        if self.path:
            pixmap = read_picture(self.path, 600)
            self.pixmap = pixmap if not pixmap.isNull() else None
        self._fit_height()
        self.update()
        self.changed.emit(self.path)

    def _fit_height(self):
        """A picture fills the full width (lined up with the buttons below), its height following its shape."""
        height = self.empty_height
        if self.pixmap is not None and self.pixmap.width() > 0:
            height = round(self.width() * self.pixmap.height() / self.pixmap.width())
            height = max(EMPTY_HEIGHT // 2, min(MAX_HEIGHT, height))
        if height != self.height():
            self.setFixedHeight(height)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if event.size().width() != event.oldSize().width():
            self._fit_height()

    def set_mask(self, path):
        """Show an inpainting mask over the image (translucent red where it may change)."""
        self.overlay = mask_overlay(path) if path else None
        self.update()

    def choose(self):
        start = str(Path(self.path).parent) if self.path else str(Path.home() / "Pictures")
        path, _ = QFileDialog.getOpenFileName(self, "Choose input image", start, IMAGE_FILTER)
        if path:
            self.set_path(path)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.activated.emit()

    def dragEnterEvent(self, event):
        if self._dropped_path(event):
            event.acceptProposedAction()

    def dropEvent(self, event):
        path = self._dropped_path(event)
        if path:
            self.set_path(path)
            event.acceptProposedAction()

    @staticmethod
    def _dropped_path(event):
        return dropped_image(event)

    def paintEvent(self, _):
        painter = QPainter(self)
        try:
            self._paint(painter)
        finally:
            painter.end()     # an exception must never leave the painter active (that crashes Qt)

    def _paint(self, painter):
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        rect = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        if self.pixmap is not None:
            size = QSizeF(self.pixmap.size()).scaled(rect.size(), Qt.KeepAspectRatio)
            target = QRectF(0, 0, size.width(), size.height())
            target.moveCenter(rect.center())
            painter.drawPixmap(target.toRect(), self.pixmap)
            if self.overlay is not None:
                painter.drawImage(target, self.overlay)
            return
        pen = QPen(self.palette().color(QPalette.PlaceholderText))
        pen.setWidthF(1.2)
        pen.setStyle(Qt.DashLine)
        painter.setPen(pen)
        painter.drawRoundedRect(rect, 10.0, 10.0)
        painter.drawText(rect, int(Qt.AlignCenter), self.empty_text)
