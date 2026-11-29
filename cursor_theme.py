"""App-wide mouse cursors: the stock Qt shapes (pointer hand, resize, move, grab, cross, not-allowed ...) are replaced by small drawn ones whose
size and colours you choose (View > Mouse cursors...). Works for every widget and graphics view in the app by watching cursor changes; switching it off
puts the stock shapes back. The drawing itself lives in midi_stave/tool_cursors.py.

CHANGELOG
2026-11-29  Fix (v2.0.9-98): the plain arrow is drawn everywhere too - every window, dialog, menu and popup gets the drawn arrow (children inherit it), re-applied when Qt unsets it (e.g. after a splitter / dock separator hover); only the samples and the roll were converted before.
2026-11-29  New (v2.0.9-95): CursorTheme (event filter), apply_all(), CursorDialog.
"""
import os
import sys

from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QGridLayout, QLabel, QVBoxLayout,
                               QWidget)

_folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "midi_stave")
if _folder not in sys.path:
    sys.path.insert(0, _folder)
import tool_cursors  # noqa: E402  # pyright: ignore[reportMissingImports]

SHAPES = {Qt.CursorShape.ArrowCursor: "select", Qt.CursorShape.PointingHandCursor: "hand", Qt.CursorShape.SizeHorCursor: "size_h",
          Qt.CursorShape.SplitHCursor: "size_h", Qt.CursorShape.SizeVerCursor: "size_v", Qt.CursorShape.SplitVCursor: "size_v",
          Qt.CursorShape.SizeAllCursor: "size_all", Qt.CursorShape.SizeBDiagCursor: "size_bdiag", Qt.CursorShape.SizeFDiagCursor: "size_fdiag",
          Qt.CursorShape.OpenHandCursor: "grab", Qt.CursorShape.ClosedHandCursor: "grabbing", Qt.CursorShape.CrossCursor: "cross",
          Qt.CursorShape.ForbiddenCursor: "forbidden"}
ORIGINAL = "_stock_cursor_shape"
_cache = {}


def _cursor(kind):
    pref = tool_cursors.prefs()
    key = (kind, pref["size"], pref["palette"])
    if key not in _cache:
        _cache[key] = tool_cursors.make(*key)
    return _cache[key]


ARROW_MARK = "_theme_arrow"


def _arrow(widget):
    """Windows, dialogs, menus and popups: the drawn arrow as their cursor (children without a cursor of their own inherit it)."""
    if not widget.isWindow():
        return
    pref = tool_cursors.prefs()
    marked = bool(widget.property(ARROW_MARK))
    if not pref["enabled"]:
        if marked:
            widget.setProperty(ARROW_MARK, None)
            widget.unsetCursor()
        return
    if widget.testAttribute(Qt.WidgetAttribute.WA_SetCursor) and not marked:
        return                                                      # the window set a cursor of its own: convert() handles it
    if marked and widget.testAttribute(Qt.WidgetAttribute.WA_SetCursor) and widget.cursor().shape() == Qt.CursorShape.BitmapCursor:
        return
    widget.setProperty(ARROW_MARK, True)
    widget.setCursor(_cursor("select"))


def convert(widget):
    """Swap a widget's stock cursor shape for the drawn one (remembering the original), or restore it when the theme is off."""
    if not widget.testAttribute(Qt.WidgetAttribute.WA_SetCursor):
        return
    pref = tool_cursors.prefs()
    shape = widget.cursor().shape()
    if shape in SHAPES:
        if pref["enabled"]:
            widget.setProperty(ORIGINAL, int(shape.value))
            widget.setCursor(_cursor(SHAPES[shape]))
    elif widget.cursor().shape() == Qt.CursorShape.BitmapCursor and widget.property(ORIGINAL) is not None and not pref["enabled"]:
        widget.setCursor(Qt.CursorShape(int(widget.property(ORIGINAL))))
        widget.setProperty(ORIGINAL, None)


class CursorTheme(QObject):
    def eventFilter(self, obj, event):
        if isinstance(obj, QWidget):
            kind = event.type()
            if kind == QEvent.Type.CursorChange:
                convert(obj)
                if obj.isWindow() and not obj.testAttribute(Qt.WidgetAttribute.WA_SetCursor):
                    _arrow(obj)                                     # Qt unset it (separator hover ended): put the drawn arrow back
            elif kind == QEvent.Type.Show and obj.isWindow():
                _arrow(obj)
        return False


_theme = None


def install(application):
    """Start watching cursor changes (once) and convert what exists now."""
    global _theme
    if _theme is None:
        _theme = CursorTheme(application)
        application.installEventFilter(_theme)
    apply_all()


def apply_all():
    """After a settings change: rebuild the cache and re-apply to every widget (stock shapes come back when switched off)."""
    _cache.clear()
    app = QApplication.instance()
    if not isinstance(app, QApplication):
        return
    pref = tool_cursors.prefs()
    for window in app.topLevelWidgets():
        if window.property(ARROW_MARK):
            window.setProperty(ARROW_MARK, None)
            window.unsetCursor()
        _arrow(window)
    for widget in app.allWidgets():
        if not widget.testAttribute(Qt.WidgetAttribute.WA_SetCursor) or widget.property(ARROW_MARK):
            continue
        original = widget.property(ORIGINAL)
        if original is not None:
            widget.setCursor(Qt.CursorShape(int(original)))              # back to the stock shape, then convert again below
            widget.setProperty(ORIGINAL, None)
        if pref["enabled"]:
            convert(widget)


class CursorDialog(QDialog):
    """View > Mouse cursors...: on / off, size and colours; the samples below show the cursor when you hover them."""

    def __init__(self, parent=None, on_change=None):
        super().__init__(parent)
        self.setWindowTitle("Mouse cursors")
        self.on_change = on_change
        pref = tool_cursors.prefs()
        outer = QVBoxLayout(self)
        form = QFormLayout()
        self.enabled = QCheckBox("Use the drawn cursors everywhere in the app")
        self.enabled.setChecked(pref["enabled"])
        form.addRow(self.enabled)
        self.size_box = QComboBox()
        for value in tool_cursors.SIZES:
            self.size_box.addItem(f"{value} px", value)
        self.size_box.setCurrentIndex(max(0, self.size_box.findData(pref["size"])))
        form.addRow("Size", self.size_box)
        self.palette_box = QComboBox()
        for name in tool_cursors.PALETTES:
            self.palette_box.addItem(name, name)
        self.palette_box.setCurrentIndex(max(0, self.palette_box.findData(pref["palette"])))
        form.addRow("Colours", self.palette_box)
        outer.addLayout(form)
        grid = QGridLayout()
        self.samples = []
        for i, (title, shape) in enumerate((("Pointer", Qt.CursorShape.PointingHandCursor), ("Resize left-right", Qt.CursorShape.SizeHorCursor),
                                             ("Resize up-down", Qt.CursorShape.SizeVerCursor), ("Resize diagonal", Qt.CursorShape.SizeFDiagCursor),
                                             ("Move", Qt.CursorShape.SizeAllCursor), ("Grab", Qt.CursorShape.OpenHandCursor),
                                             ("Dragging", Qt.CursorShape.ClosedHandCursor), ("Cross", Qt.CursorShape.CrossCursor),
                                             ("Not allowed", Qt.CursorShape.ForbiddenCursor))):
            label = QLabel(title)
            label.setFrameShape(QLabel.Shape.Panel)
            label.setMargin(6)
            label.setCursor(shape)
            grid.addWidget(label, i // 3, i % 3)
            self.samples.append(label)
        outer.addLayout(grid)
        outer.addWidget(QLabel("Move the mouse over a sample to see its cursor. Text, busy and other special cursors keep the system look."))
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.rejected.connect(self.close)
        outer.addWidget(buttons)
        for signal in (self.enabled.toggled, self.size_box.currentIndexChanged, self.palette_box.currentIndexChanged):
            signal.connect(self.changed)
        for label in self.samples:
            convert(label)

    def changed(self, *_):
        tool_cursors.set_pref("enabled", self.enabled.isChecked())
        tool_cursors.set_pref("size", int(self.size_box.currentData()))
        tool_cursors.set_pref("palette", str(self.palette_box.currentData()))
        apply_all()
        if self.on_change:
            self.on_change()
