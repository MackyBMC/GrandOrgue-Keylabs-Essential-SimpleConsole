"""A colour wheel picker: hue around the ring, saturation towards the rim, a brightness slider and a hex field.

CHANGELOG
2026-12-01  New (v2.0.9-112): ColourWheel widget and pick_colour(); the Appearance dialog uses it for the accent and the background colours.

pick_colour(parent, initial, title, live=None, reset=None) returns the chosen "#rrggbb" or None. live(colour) is called while the wheel is
dragged (the caller can restyle the app at once); on Cancel the caller is told the original colour again so the app is put back.
"""
import math
from typing import Callable, Optional

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QBrush, QColor, QConicalGradient, QPainter, QPen, QRadialGradient
from PySide6.QtWidgets import QDialog, QDialogButtonBox, QHBoxLayout, QLabel, QLineEdit, QPushButton, QSlider, QVBoxLayout, QWidget


class ColourWheel(QWidget):
    changed = Signal(QColor)

    def __init__(self, colour="#808080", parent=None):
        super().__init__(parent)
        c = QColor(colour)
        self.h, self.s, self.v = max(0.0, c.hsvHueF()), c.hsvSaturationF(), c.valueF()
        self.setMinimumSize(220, 220)
        self.setCursor(Qt.CursorShape.CrossCursor)

    def colour(self):
        return QColor.fromHsvF(self.h % 1.0, min(1.0, max(0.0, self.s)), min(1.0, max(0.0, self.v)))

    def set_colour(self, colour):
        c = QColor(colour)
        if c.hsvSaturationF() > 0.001 and c.hsvHueF() >= 0:
            self.h = c.hsvHueF()
        self.s, self.v = c.hsvSaturationF(), c.valueF()
        self.update()

    def set_value(self, v):
        self.v = v
        self.update()
        self.changed.emit(self.colour())

    def _disc(self):
        side = min(self.width(), self.height()) - 12
        return QRectF((self.width() - side) / 2, (self.height() - side) / 2, side, side)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = self._disc()
        centre = r.center()
        hue = QConicalGradient(centre, 0)
        for i in range(13):
            hue.setColorAt(i / 12, QColor.fromHsvF((i % 12) / 12, 1.0, self.v))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QBrush(hue))
        p.drawEllipse(r)
        sat = QRadialGradient(centre, r.width() / 2)
        grey = QColor.fromHsvF(0, 0, self.v)
        sat.setColorAt(0, grey)
        grey.setAlpha(0)
        sat.setColorAt(1, grey)
        p.setBrush(QBrush(sat))
        p.drawEllipse(r)
        angle = self.h * 2 * math.pi
        radius = self.s * r.width() / 2
        pos = QPointF(centre.x() + radius * math.cos(angle), centre.y() - radius * math.sin(angle))
        p.setBrush(self.colour())
        p.setPen(QPen(QColor("#000000"), 3))
        p.drawEllipse(pos, 7, 7)
        p.setPen(QPen(QColor("#ffffff"), 1.5))
        p.drawEllipse(pos, 7, 7)

    def _pick(self, point):
        r = self._disc()
        dx, dy = point.x() - r.center().x(), r.center().y() - point.y()
        self.s = min(1.0, math.hypot(dx, dy) / (r.width() / 2))
        if self.s > 0.01:
            self.h = (math.atan2(dy, dx) / (2 * math.pi)) % 1.0
        self.update()
        self.changed.emit(self.colour())

    def mousePressEvent(self, event):
        self._pick(event.position())

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._pick(event.position())


class WheelDialog(QDialog):
    def __init__(self, parent, initial, title, live: Optional[Callable[[str], None]] = None, reset: Optional[Callable[[], None]] = None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.initial, self.live, self.reset_cb, self.result_colour = QColor(initial).name(), live, reset, None
        lay = QVBoxLayout(self)
        self.wheel = ColourWheel(initial)
        lay.addWidget(self.wheel, 1)
        row = QHBoxLayout()
        row.addWidget(QLabel("Brightness"))
        self.bright = QSlider(Qt.Orientation.Horizontal)
        self.bright.setRange(0, 255)
        self.bright.setValue(round(self.wheel.v * 255))
        row.addWidget(self.bright, 1)
        lay.addLayout(row)
        row = QHBoxLayout()
        self.hex = QLineEdit(self.initial)
        self.hex.setMaximumWidth(90)
        self.swatch = QLabel()
        self.swatch.setFixedSize(60, 22)
        row.addWidget(QLabel("Hex"))
        row.addWidget(self.hex)
        row.addWidget(self.swatch)
        row.addStretch(1)
        lay.addLayout(row)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        if reset is not None:
            default = QPushButton("Theme default")
            buttons.addButton(default, QDialogButtonBox.ButtonRole.ResetRole)
            default.clicked.connect(self._default)
        buttons.accepted.connect(self._ok)
        buttons.rejected.connect(self._cancel)
        lay.addWidget(buttons)
        self.wheel.changed.connect(self._from_wheel)
        self.bright.valueChanged.connect(lambda n: self.wheel.set_value(n / 255))
        self.hex.editingFinished.connect(self._from_hex)
        self._paint_swatch()

    def _paint_swatch(self):
        self.swatch.setStyleSheet(f"background: {self.wheel.colour().name()}; border: 1px solid #000;")

    def _from_wheel(self, colour):
        self.hex.setText(colour.name())
        self.bright.blockSignals(True)
        self.bright.setValue(round(self.wheel.v * 255))
        self.bright.blockSignals(False)
        self._paint_swatch()
        if self.live:
            self.live(colour.name())

    def _from_hex(self):
        c = QColor(self.hex.text().strip())
        if c.isValid():
            self.wheel.set_colour(c)
            self.bright.blockSignals(True)
            self.bright.setValue(round(self.wheel.v * 255))
            self.bright.blockSignals(False)
            self._paint_swatch()
            if self.live:
                self.live(c.name())
        else:
            self.hex.setText(self.wheel.colour().name())

    def _default(self):
        self.result_colour = ""
        if self.reset_cb:
            self.reset_cb()
        self.accept()

    def _ok(self):
        self.result_colour = self.wheel.colour().name()
        self.accept()

    def _cancel(self):
        if self.live:
            self.live(self.initial)
        self.reject()


def pick_colour(parent, initial, title="Colour", live=None, reset=None):
    """Run the wheel dialog; returns "#rrggbb", "" when Theme default was chosen, or None when cancelled."""
    dialog = WheelDialog(parent, initial, title, live, reset)
    return dialog.result_colour if dialog.exec() == QDialog.DialogCode.Accepted else None
