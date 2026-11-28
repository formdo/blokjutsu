"""About Blokjutsu: on the Mac, the system's own About panel (icon, name, version, one line, copyright)."""
from __future__ import annotations

import sys

from .. import __version__
from .theme import RESOURCES

TAGLINE = "Generate and edit images with text prompts."
COPYRIGHT = "© 2026 Blokjutsu authors"


def show_about(parent):
    if sys.platform == "darwin" and _native_about():
        return
    from PySide6.QtWidgets import QMessageBox
    QMessageBox.about(parent, "About Blokjutsu",
                      f'<p align="center"><b>Blokjutsu</b></p><p align="center">Version {__version__}</p>'
                      f'<p align="center">{TAGLINE}</p><p align="center">{COPYRIGHT}</p>')


def _native_about():
    try:
        from AppKit import (
            NSApplication, NSAttributedString, NSColor, NSFont, NSFontAttributeName,
            NSForegroundColorAttributeName, NSImage, NSMutableParagraphStyle, NSParagraphStyleAttributeName,
            NSTextAlignmentCenter,
        )
    except ImportError:
        return False
    centred = NSMutableParagraphStyle.alloc().init()
    centred.setAlignment_(NSTextAlignmentCenter)
    credits = NSAttributedString.alloc().initWithString_attributes_(TAGLINE, {
        NSFontAttributeName: NSFont.systemFontOfSize_(NSFont.systemFontSize()),
        NSForegroundColorAttributeName: NSColor.labelColor(),
        NSParagraphStyleAttributeName: centred,
    })
    options = {"ApplicationName": "Blokjutsu", "ApplicationVersion": __version__,
               "Version": __version__,                     # the same as the version: no "(build)" after it
               "Credits": credits, "Copyright": COPYRIGHT}
    icon = NSImage.alloc().initWithContentsOfFile_(str(RESOURCES / "icon.png"))
    if icon is not None:
        options["ApplicationIcon"] = icon
    NSApplication.sharedApplication().orderFrontStandardAboutPanelWithOptions_(options)
    return True
