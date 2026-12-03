"""A status bar drawn over the bottom of a viewport that shows, at a glance, that keyboard editing is on and what state it is in.

CHANGELOG
2026-12-03  New (v2.1.1-04): KeyHud - used by the roll's KeyEditor and the score's ScoreKeys.

show_state(chip, colour, parts, hint): chip = the mode word on a coloured tab ("EDIT", "GRAB", ...), parts = the facts (position, pitch, length, chord ...),
hint = the keys that matter right now. It never takes the mouse or the focus.
"""
from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtWidgets import QLabel, QWidget

COLOURS = {"edit": "#f2c94c", "grab": "#ff8a3d", "select": "#5ab0ff", "off": "#7a8794"}


class KeyHud(QLabel):
    def __init__(self, viewport: QWidget):
        super().__init__(viewport)
        self.view = viewport
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        self.setTextFormat(Qt.TextFormat.RichText)
        self.setWordWrap(True)
        self.setStyleSheet("background: rgba(16,20,26,232); color: #e8ecf1; border-top: 2px solid #f2c94c; padding: 3px 8px;")
        self.hide()
        self._watch = _Resize(self)
        viewport.installEventFilter(self._watch)

    def show_state(self, chip, colour, parts, hint=""):
        tab = f'<span style="background:{colour};color:#14181e;"><b>&nbsp;{chip}&nbsp;</b></span>'
        facts = " &nbsp;<span style='color:#7a8794'>|</span>&nbsp; ".join(parts)
        tail = f"<br><span style='color:#9fb0bf'>{hint}</span>" if hint else ""
        self.setStyleSheet(f"background: rgba(16,20,26,232); color: #e8ecf1; border-top: 2px solid {colour}; padding: 3px 8px;")
        self.setText(f"{tab} &nbsp; {facts}{tail}")
        self.place()
        self.show()
        self.raise_()

    def place(self):
        self.setFixedWidth(max(120, self.view.width()))
        self.adjustSize()
        self.setFixedWidth(max(120, self.view.width()))
        self.move(0, max(0, self.view.height() - self.height()))


class _Resize(QObject):
    def __init__(self, hud: KeyHud):
        super().__init__(hud)
        self.hud = hud

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Resize and self.hud.isVisible():
            self.hud.place()
        return False
