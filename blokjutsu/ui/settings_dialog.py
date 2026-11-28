"""Settings… (⌘,): preferences for the app as a whole, apart from the settings for each picture. Like a Mac settings
window it applies every change at once and has no OK or Cancel; close it when done."""
from __future__ import annotations

from PySide6.QtGui import QKeySequence, QShortcut
from PySide6.QtWidgets import QDialog, QFormLayout, QHBoxLayout, QLineEdit, QSpinBox, QToolButton

from ..settings import app_home, tilde
from .icons import icon
from .toggle import ToggleSwitch
from .widgets import labelled


class SettingsDialog(QDialog):
    """rows: (label, help key, widget or layout) from the controls (output folder, size step, think first, low
    memory, settings in PNG); on_live and on_cache receive changes to the live preview and the image cache."""

    def __init__(self, rows, live_preview, cache_mb, reveal, on_live, on_cache, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.setModal(False)
        self.live_preview = ToggleSwitch()
        self.live_preview.setChecked(live_preview)
        self.live_preview.toggled.connect(on_live)
        self.cache_mb = QSpinBox(minimum=256, maximum=262144, singleStep=1024, suffix=" MB")
        self.cache_mb.setValue(cache_mb)
        self.cache_mb.valueChanged.connect(on_cache)
        home = QLineEdit(tilde(app_home()), readOnly=True)
        home.setToolTip("Where Blokjutsu keeps its models, LoRAs and history; not changeable")
        show = QToolButton(icon=icon("folder"), toolTip="Show in Finder", objectName="folderButton")
        show.clicked.connect(lambda: reveal(app_home()))
        home_row = QHBoxLayout()
        home_row.addWidget(home, 1)
        home_row.addWidget(show)
        QShortcut(QKeySequence.Close, self, self.close)

        form = QFormLayout(self)
        form.setContentsMargins(20, 18, 20, 18)
        form.setVerticalSpacing(12)
        for text, key, field in rows:
            form.addRow(labelled(text, key), field)
        form.addRow(labelled("Live preview", "live_preview"), self.live_preview)
        form.addRow(labelled("Image cache", "image_cache"), self.cache_mb)
        form.addRow(labelled("App data", "app_data"), home_row)
        self.setMinimumWidth(520)
