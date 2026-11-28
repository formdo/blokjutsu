"""Entry point: `python -m blokjutsu [--fake]` or the `blokjutsu` script."""
from __future__ import annotations

import argparse
import importlib
import logging
import os
import sys
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from . import __version__
from .settings import SUPPORT, use_own_model_folder

ICON = Path(__file__).with_name("resources") / "icon.png"


class KnownNoise(logging.Filter):
    """Drops log lines that are known to be harmless here, each matched by a phrase only it contains."""

    PHRASES = (
        "were passed to MOSSImageScheduler",          # the scheduler config's FlowMatchEuler fields
        "were passed to AutoencoderKLFlux2",          # force_upcast in the VAE config, unused by that class
        "is falling back to its reference PyTorch implementation",   # CUDA-only kernels, unavailable on a Mac
        "Redirects are currently not supported in MacOs",           # torch.distributed, which isn't used
    )

    def filter(self, record):
        message = record.getMessage()
        return not any(phrase in message for phrase in self.PHRASES)


TRIAL_HOME = SUPPORT / "Blokjutsu Trial.noindex"   # --fake, kept apart

def set_macos_app_name(name):
    """Menu-bar name when launched through a venv interpreter rather than a real bundle executable."""
    if sys.platform != "darwin":
        return
    try:
        from Foundation import NSBundle
    except ImportError:
        return
    info = NSBundle.mainBundle().localizedInfoDictionary() or NSBundle.mainBundle().infoDictionary()
    if info is not None:
        info["CFBundleName"] = name


UNWANTED_EDIT_ITEMS = {"Writing Tools", "AutoFill", "Start Dictation…", "Emoji & Symbols"}
EDIT_TITLE = "Edit\u2060"    # "Edit" with an invisible word joiner: AppKit adds its own items to a menu named "Edit"


def no_system_edit_items():
    """Ask AppKit, in this app's own defaults, not to add Dictation, Emoji & Symbols or AutoFill; call before
    the QApplication exists."""
    if sys.platform != "darwin":
        return
    try:
        from Foundation import NSUserDefaults
    except ImportError:
        return
    defaults = NSUserDefaults.standardUserDefaults()
    defaults.setBool_forKey_(True, "NSDisabledDictationMenuItem")
    defaults.setBool_forKey_(True, "NSDisabledCharacterPaletteMenuItem")
    defaults.setBool_forKey_(False, "NSAutoFillHeuristicControllerEnabled")


def trim_edit_menu():
    """Remove the items macOS adds to every Edit menu that do nothing here; call after launch."""
    if sys.platform != "darwin":
        return
    try:
        from AppKit import NSApplication
    except ImportError:
        return
    main = NSApplication.sharedApplication().mainMenu()
    item = main.itemWithTitle_(EDIT_TITLE) or main.itemWithTitle_("Edit")
    menu = item.submenu() if item is not None else None
    if menu is None:
        return
    for entry in list(menu.itemArray()):
        if entry.title() in UNWANTED_EDIT_ITEMS:
            menu.removeItem_(entry)
    while menu.numberOfItems() and menu.itemAtIndex_(menu.numberOfItems() - 1).isSeparatorItem():
        menu.removeItemAtIndex_(menu.numberOfItems() - 1)


def quiet_third_party():
    """Silence known-harmless startup chatter; real warnings and errors still get through."""
    import warnings

    warnings.filterwarnings("ignore", message=r".*`torch_dtype` is deprecated", category=FutureWarning)
    warnings.filterwarnings("ignore", message=r".*is falling back to its reference PyTorch implementation")
    try:
        import threading

        from tqdm import tqdm
        tqdm.set_lock(threading.RLock())   # not its default multiprocessing lock, a semaphore left over at exit
    except ImportError:
        pass
    noise = KnownNoise()
    for name in ("diffusers.configuration_utils", "torch.distributed.elastic.multiprocessing.redirects"):
        logging.getLogger(name).addFilter(noise)    # filters on the logger a message is logged to
    logging.captureWarnings(True)                   # Python warnings go to the log, not the terminal
    for library in ("transformers", "diffusers"):   # their messages through ours (log file; terminal for errors),
        try:                                        # and no loading progress bars
            module = importlib.import_module(f"{library}.utils.logging")
            module.disable_default_handler()
            module.enable_propagation()
            module.disable_progress_bar()
        except (ImportError, AttributeError):
            pass
    for name in ("", "transformers", "diffusers", "torch"):
        for handler in logging.getLogger(name).handlers:
            handler.addFilter(noise)                # whatever module inside the library logs them


def enable_crash_reports():
    """Print the Python stack on native crashes (including macOS 'trace trap') and log Qt's own messages."""
    import faulthandler
    import signal

    faulthandler.enable(all_threads=True)
    for name in ("SIGTRAP", "SIGUSR1"):
        if hasattr(signal, name):
            faulthandler.register(getattr(signal, name), all_threads=True, chain=True)

    from PySide6.QtCore import qInstallMessageHandler

    qt_log = logging.getLogger("qt")

    def handler(kind, context, message):
        if "outside any known screen" in message:     # Qt placing a never-shown helper window; harmless
            return
        qt_log.warning("%s (%s:%s)", message, context.file, context.line)
        sys.stderr.flush()

    qInstallMessageHandler(handler)


def main(argv=None):
    from .network import go_offline

    go_offline()                   # before anything imports huggingface_hub / diffusers / transformers
    enable_crash_reports()
    parser = argparse.ArgumentParser(prog="blokjutsu")
    parser.add_argument("--verbose", action="store_true",
                        help="show informational messages in the terminal too (they always go to the log)")
    parser.add_argument("--fake", action="store_true", help="draw placeholder images instead of loading the model")
    parser.add_argument("--first-run", action="store_true",
                        help="with --fake: behave as if nothing is downloaded yet (simulated downloads)")
    parser.add_argument("--home", help="folder for settings and logs (default: $BLOKJUTSU_HOME or "
                                       "~/Library/Application Support/Blokjutsu.noindex; with --fake, "
                                       "…/Blokjutsu Trial.noindex)")
    args, qt_args = parser.parse_known_args(argv)
    if args.home:
        os.environ["BLOKJUTSU_HOME"] = args.home
    elif args.fake and "BLOKJUTSU_HOME" not in os.environ:
        os.environ["BLOKJUTSU_HOME"] = str(TRIAL_HOME)
    use_own_model_folder()
    os.environ.setdefault("PYTORCH_ENABLE_MPS_FALLBACK", "1")
    console = logging.StreamHandler()
    console.setLevel(logging.INFO if args.verbose else logging.ERROR)   # the log file gets INFO and up regardless
    console.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    logging.basicConfig(level=logging.INFO, handlers=[console])
    from .logs import log_to_file
    log_to_file()
    quiet_third_party()

    set_macos_app_name("Blokjutsu")
    no_system_edit_items()
    app = QApplication([sys.argv[0], *qt_args])
    app.setApplicationName("Blokjutsu")
    app.setOrganizationName("Blokjutsu")
    app.setApplicationVersion(__version__)
    app.setWindowIcon(QIcon(str(ICON)))

    from .settings import app_home
    from .single_instance import SingleInstance

    instance = SingleInstance(app_home())
    if not instance.acquire():
        logging.info("Blokjutsu is already running for %s; activating it.", app_home())
        return

    from .backend import Backend, FakeBackend
    from .ui.main_window import MainWindow

    fake = args.fake or os.environ.get("BLOKJUTSU_FAKE") == "1"
    from .ui import input as input_policy

    input_filters = input_policy.install(app)  # noqa: F841  (kept alive for the app's lifetime)
    from .ui import theme
    button_fitter = theme.install_button_fitter(app)  # noqa: F841
    window = MainWindow(FakeBackend(first_run=args.first_run) if fake else Backend())
    if fake:
        window.setWindowTitle("Blokjutsu (fake backend)")
    instance.listen(window.bring_to_front)
    window.show()
    QTimer.singleShot(0, trim_edit_menu)
    window.edit_menu.aboutToShow.connect(trim_edit_menu)     # AppKit may add items again when the menu opens
    code = app.exec()
    try:
        window.shutdown()
        instance.release()
        logging.shutdown()
    finally:
        os._exit(code)  # skip interpreter teardown, where PyTorch's Metal state and Qt objects can crash on exit
