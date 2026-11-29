"""Key tips: hold Shift, Ctrl or Alt for a moment and a small card lists what that key does in the window you are in; while Alt is held the
tools that have a one-letter key get a little letter badge. Nothing is consumed - the keys keep working as before.

CHANGELOG
2026-11-29  New (v2.0.9-104): KeyTips (application event filter), install(), enabled() / set_enabled(); View > Show key tips when a modifier is held.

Where the rows come from: every QAction of the active window whose shortcut uses the held modifier, plus whatever the focused widget's
window offers through an optional  key_tips(modifier) -> [(keys, text)]  (the Piano Roll and Stave editors list their keyboard-mode keys there)
and  key_tip_badges() -> [(widget, letter)].
"""
from typing import Any

from PySide6.QtCore import QEvent, QObject, QSettings, Qt, QTimer
from PySide6.QtGui import QAction, QKeyEvent
from PySide6.QtWidgets import (QAbstractSpinBox, QApplication, QComboBox, QLabel, QLineEdit, QPlainTextEdit, QTextEdit,
                               QToolButton, QWidget)

MODS = {Qt.Key.Key_Shift: ("shift", "Shift", Qt.KeyboardModifier.ShiftModifier), Qt.Key.Key_Control: ("ctrl", "Ctrl", Qt.KeyboardModifier.ControlModifier),
        Qt.Key.Key_Alt: ("alt", "Alt", Qt.KeyboardModifier.AltModifier)}
SETTINGS = ("KeyLabGrandOrgue", "MidiStave")
_installed = []


def enabled():
    return str(QSettings(*SETTINGS).value("key_tips", "true")).lower() != "false"


def set_enabled(on):
    QSettings(*SETTINGS).setValue("key_tips", bool(on))


def delay_ms():
    try:
        return max(250, min(3000, int(str(QSettings(*SETTINGS).value("key_tips_ms", 600)))))
    except ValueError:
        return 600


class KeyTips(QObject):
    def __init__(self, application):
        super().__init__(application)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self._show)
        self.held = None                 # (name, label) of the modifier being held
        self.card = None
        self.badges = []
        self.restore = None              # widget that had the focus when the card appeared (Alt alone would leave it on the menu bar)

    # ---- watching the keys (never consumes an event)
    def eventFilter(self, obj, event):
        kind = event.type()
        if kind == QEvent.Type.KeyPress and isinstance(event, QKeyEvent):
            spec = MODS.get(event.key())              # type: ignore[call-overload]
            if spec is not None and not event.isAutoRepeat():
                if enabled() and self.held is None:
                    self.held = spec
                    self.timer.start(delay_ms())
            elif spec is None:
                self._hide()                          # a real key was pressed: the modifier is being used, not held for help
        elif kind == QEvent.Type.ShortcutOverride and isinstance(event, QKeyEvent):
            if MODS.get(event.key()) is None:                # type: ignore[call-overload]
                self._hide()                                 # Ctrl+Z and friends never arrive as a plain key press: this is the signal
        elif kind == QEvent.Type.KeyRelease and isinstance(event, QKeyEvent):
            if MODS.get(event.key()) is not None:     # type: ignore[call-overload]
                self._hide()
        elif kind in (QEvent.Type.WindowDeactivate, QEvent.Type.FocusOut) and self.held is not None and obj is QApplication.activeWindow():
            self._hide()
        return False

    def _typing(self):
        w = QApplication.focusWidget()
        return isinstance(w, (QLineEdit, QTextEdit, QPlainTextEdit, QAbstractSpinBox)) or (isinstance(w, QComboBox) and w.isEditable())

    # ---- what to show
    def _providers(self):
        seen, w = [], QApplication.focusWidget() or QApplication.activeWindow()
        while w is not None:
            if callable(getattr(w, "key_tips", None)) or callable(getattr(w, "key_tip_badges", None)):
                seen.append(w)
            w = w.parentWidget()
        return seen

    def rows(self, name, label):
        rows, keys, from_actions = [], set(), []

        def add(keystr, text):
            if keystr not in keys and text:
                keys.add(keystr)
                rows.append((keystr, text))
        for provider in self._providers():
            fn: Any = getattr(provider, "key_tips", None)
            found: Any = fn(name) if callable(fn) else None
            for keystr, text in found or []:
                add(keystr, text)
        window = QApplication.activeWindow()
        if window is not None:
            for action in window.findChildren(QAction):
                text = action.text().replace("&", "").split("\t")[0].strip()
                for seq in action.shortcuts():
                    shown = seq.toString()
                    if label in shown.split("+")[:-1]:             # the held modifier is part of the shortcut
                        from_actions.append((shown, text))
        for shown, text in sorted(from_actions):
            add(shown, text)
        return rows

    def _show(self):
        if self.held is None or self._typing() or not QApplication.activeWindow():
            return
        name, label, _mod = self.held
        self.restore = QApplication.focusWidget()
        rows = self.rows(name, label)
        if rows:
            self._card(label, rows)
        if name == "alt":
            self._badges()

    def _card(self, label, rows):
        window = QApplication.activeWindow()
        if window is None:
            return
        if self.card is None:
            card = QLabel(None, Qt.WindowType.ToolTip | Qt.WindowType.FramelessWindowHint)
            card.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            card.setAttribute(Qt.WidgetAttribute.WA_ShowWithoutActivating)
            card.setStyleSheet("background: rgba(20,24,30,235); color: #e8ecf1; border: 1px solid #f2c94c; border-radius: 6px; padding: 8px;")
            self.card = card
        body = "<br>".join(f"<b>{k}</b> &nbsp; {t}" for k, t in rows[:18])
        self.card.setText(f"<b>Holding {label}</b><br>{body}")
        self.card.adjustSize()
        geo = window.frameGeometry()
        self.card.move(geo.center().x() - self.card.width() // 2, geo.top() + 60)
        self.card.show()

    def _badges(self):
        window = QApplication.activeWindow()
        wanted = []
        for provider in self._providers():
            fn: Any = getattr(provider, "key_tip_badges", None)
            found: Any = fn() if callable(fn) else None
            wanted.extend(found or [])
        if window is not None:
            for button in window.findChildren(QToolButton):
                action = button.defaultAction()
                if action is not None and button.isVisible():
                    for seq in action.shortcuts():
                        if seq.count() == 1 and "+" not in seq.toString():
                            wanted.append((button, seq.toString()))
        done = set()
        for widget, letter in wanted:
            if not isinstance(widget, QWidget) or id(widget) in done or not widget.isVisible():
                continue
            done.add(id(widget))
            tag = QLabel(letter.upper(), widget)
            tag.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            tag.setStyleSheet("background:#f2c94c;color:#14181e;border-radius:3px;padding:0 3px;font-weight:bold;font-size:10px;")
            tag.adjustSize()
            tag.move(max(0, widget.width() - tag.width() - 1), 1)
            tag.show()
            tag.raise_()
            self.badges.append(tag)

    def _hide(self):
        self.timer.stop()
        held, self.held = self.held, None
        if self.card is not None:
            self.card.hide()
        for tag in self.badges:
            tag.hide()
            tag.deleteLater()
        self.badges = []
        widget, self.restore = self.restore, None
        if widget is not None and held is not None and held[0] == "alt":        # releasing Alt would otherwise park the focus on the menu bar
            QTimer.singleShot(40, lambda: widget.setFocus() if widget.isVisible() else None)


def install(application):
    """Once per QApplication."""
    if not _installed:
        tips = KeyTips(application)
        application.installEventFilter(tips)
        _installed.append(tips)
    return _installed[0]


def menu_action(menu, text="Show key tips when Shift / Ctrl / Alt is held"):
    """A checkable View-menu entry bound to the saved setting."""
    action = menu.addAction(text)
    action.setCheckable(True)
    action.setChecked(enabled())
    action.toggled.connect(set_enabled)
    return action

