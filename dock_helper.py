"""One way to put a panel into a window as a dock that can be dragged, floated, resized and closed (View menu entry brings it back).
The window's dock layout is remembered per key. Use this for every new panel in a QMainWindow.

Look: a slim title bar (small text, float and close buttons, double-click floats / docks) in the theme's colours, and a floating dock can be made
translucent from its right-click menu (remembered per dock), like the floating LCD.

CHANGELOG
2026-11-30  Docking fix (v2.0.9-110): hovering a title bar no longer restyles the dock (it re-laid the dock out under the mouse while it was dragged); the outline only follows Resize / Show.
2026-11-29  Frame colour toggle (v2.0.9-109): frame_colour() / accent_on(): frames, grip dots and lines use the accent or a neutral colour.
2026-11-29  LCD panel frame (v2.0.9-108): DockFrame keeps its content reachable (release()), lights its line on hover, and DockOutline stays out of its way.
2026-11-29  Detach cues (v2.0.9-107): the panel frame gets a single black 1 px line on the outside of the accent (3 px in all, 4 px floating).
2026-11-29  Detach cues (v2.0.9-106): SlimTitle draws grip dots and a lit underline, lights the dock border on hover, and only shows the float / close buttons the dock allows.
2026-11-25  Optional soft panel shadow inside the frame (gui_metrics: shadow_*); preview mode for the Appearance > Studio miniature.
2026-11-23  Grip sits 3 px further in from the corner.
2026-11-23  The corner grip is our own widget placed in the real bottom-right corner (QSizeGrip placed itself wrongly inside the dock).
2026-11-23  DockFrame: the floating LCD's layered frame (grey, accent line, darker panel, small margin) and a corner grip while floating.
2026-11-23  Slim title bar with float / close buttons and an opacity menu for the floating dock.
2026-11-22  New.
"""
from typing import Any

from PySide6.QtCore import QEvent, QPointF, QRectF, QSettings, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (QDockWidget, QHBoxLayout, QLabel, QMainWindow, QMenu, QToolButton, QVBoxLayout,
                               QWidget)

OPACITIES = (100, 90, 80, 70, 55, 40)


def accent_on() -> bool:
    """View > Panel frame > Accent colour: the frames, grip dots and lines use the theme accent (on) or the theme's quiet border colour (off)."""
    return str(QSettings("KeyLabGrandOrgue", "MidiStave").value("dock_accent", "true")).lower() != "false"


def frame_colour(tokens: dict) -> QColor:
    """The colour of every panel frame line: the accent, or - toggled off - a neutral one mixed from the theme's border and text colours."""
    if accent_on():
        return QColor(tokens["accent"])
    border, text = QColor(tokens["border"]), QColor(tokens["text"])
    return QColor(int(border.red() * 0.6 + text.red() * 0.4), int(border.green() * 0.6 + text.green() * 0.4), int(border.blue() * 0.6 + text.blue() * 0.4))


class Grip(QWidget):
    """The dotted corner that resizes a floating dock (drawn and placed by us, so it always sits in the real bottom-right corner)."""
    SIZE = 14

    def __init__(self, parent: QWidget):
        super().__init__(parent)
        self.setFixedSize(self.SIZE, self.SIZE)
        self.setCursor(Qt.CursorShape.SizeFDiagCursor)
        self._start: tuple[QPointF, QSize] | None = None

    def paintEvent(self, event) -> None:
        try:
            import themes
            colour = QColor(themes.tokens()["accent"])
        except Exception:
            colour = QColor("#3daee9")
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(colour)
        for row in range(3):
            for column in range(3 - row):
                painter.drawEllipse(QPointF(self.SIZE - 3 - column * 4, self.SIZE - 3 - row * 4), 1.0, 1.0)
        painter.end()

    def mousePressEvent(self, event) -> None:
        self._start = (event.globalPosition(), self.window().size())

    def mouseMoveEvent(self, event) -> None:
        if self._start is not None:
            delta = event.globalPosition() - self._start[0]
            size = self._start[1]
            self.window().resize(max(160, size.width() + int(delta.x())), max(80, size.height() + int(delta.y())))

    def mouseReleaseEvent(self, event) -> None:
        self._start = None


class DockFrame(QWidget):
    """The floating LCD's frame around a dock's content: window grey, a thin accent line, a darker panel, a small margin, and (floating)
    the dotted corner grip that shows it can be resized."""

    def __init__(self, inner: QWidget, dock: QDockWidget, preview: bool = False):
        super().__init__()
        self.dock = dock
        self.inner: QWidget | None = inner
        self.auto = False                      # True when dock_cues wrapped an existing panel (and may unwrap it again)
        self._layout = QVBoxLayout(self)
        self._layout.setSpacing(0)
        self._layout.addWidget(inner)
        self.grip = Grip(self)
        self.grip.setVisible(preview or dock.isFloating())
        if not preview:
            dock.topLevelChanged.connect(self.grip.setVisible)
        self._restyle()
        try:
            import themes
            themes.bus.changed.connect(self._restyle)        # shadow metrics changed in Appearance > Studio
        except Exception:
            pass

    def release(self) -> QWidget | None:
        """Take the content out again (the frame is then thrown away by the caller)."""
        inner, self.inner = self.inner, None
        if inner is not None:
            self._layout.removeWidget(inner)
            inner.setParent(None)
        return inner

    def _shadow(self) -> tuple[bool, int, int, int, float]:
        """(on, blur, dx, dy, strength) of the panel shadow metrics."""
        try:
            import gui_metrics as gm
            return (bool(gm.get("shadow_enabled")), int(gm.get("shadow_blur")), int(gm.get("shadow_dx")),
                    int(gm.get("shadow_dy")), int(gm.get("shadow_opacity")) / 100.0)
        except Exception:
            return False, 0, 0, 0, 0.0

    def _pad(self) -> int:
        on, blur, dx, dy, _strength = self._shadow()
        return (-(-blur // 3) + max(abs(dx), abs(dy)) // 2) if on else 0

    def _restyle(self) -> None:
        pad = self._pad()
        self._layout.setContentsMargins(6 + pad, 5 + pad, 6 + pad, 6 + pad)
        self.update()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        self.grip.move(self.width() - Grip.SIZE - 4 - self._pad(), self.height() - Grip.SIZE - 4 - self._pad())
        self.grip.raise_()

    def paintEvent(self, event) -> None:
        try:
            import themes
            tokens = themes.tokens()
            window, base, accent = QColor(tokens["window"]), QColor(tokens["base"]), frame_colour(tokens)
        except Exception:
            window, base, accent = QColor("#31363b"), QColor("#232629"), QColor("#3daee9")
        painter = QPainter(self)
        painter.fillRect(self.rect(), window)
        pad = self._pad()
        panel = QRectF(self.rect()).adjusted(2.5 + pad, 1.5 + pad, -2.5 - pad, -2.5 - pad)
        on, _blur, dx, dy, strength = self._shadow()
        if on and strength > 0:                                    # soft shadow: stacked translucent rounded rects inside the frame margin
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            painter.setPen(Qt.PenStyle.NoPen)
            steps = max(1, pad + 2)
            for i in range(steps, 0, -1):
                alpha = int(255 * strength * 0.5 * (1.0 - i / (steps + 1)) ** 2)
                painter.setBrush(QColor(0, 0, 0, alpha))
                painter.drawRoundedRect(panel.translated(dx, dy).adjusted(-i, -i, i, i), 2 + i, 2 + i)
        hot = bool(self.dock.property("hot")) if hasattr(self, "dock") else False
        painter.setPen(QPen(accent, 2 if hot else 1))                      # brighter line while the mouse is on the title bar
        painter.setBrush(base.darker(125))
        painter.drawRoundedRect(panel, 2, 2)
        painter.end()


class DockOutline(QWidget):
    """A thin coloured frame drawn over the edge of a dock (Qt draws no border around a docked panel): muted accent at rest, bright accent while
    the mouse is on the title bar or the panel floats. Mouse-transparent: 1 px black outside, then 2 px (3 px floating) of accent."""

    def __init__(self, dock: QDockWidget):
        super().__init__(dock)
        self.dock = dock
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        dock.installEventFilter(self)
        self.setGeometry(dock.rect())
        self.raise_()
        self.show()

    def eventFilter(self, obj, event) -> bool:
        if obj is self.dock and event.type() in (QEvent.Type.Resize, QEvent.Type.Show):
            if self.geometry() != self.dock.rect():
                self.setGeometry(self.dock.rect())
            if event.type() == QEvent.Type.Show:
                self.raise_()
        return False

    def paintEvent(self, event) -> None:
        if isinstance(self.dock.widget(), DockFrame):          # the LCD frame already outlines this panel
            return
        try:
            import themes
            tokens = themes.tokens()
            accent, window = frame_colour(tokens), QColor(tokens["window"])
        except Exception:
            accent, window = QColor("#3daee9"), QColor("#31363b")
        floating = self.dock.isFloating()
        bright = floating or bool(self.dock.property("hot"))
        width = 3 if floating else 2
        colour = accent if bright else QColor(int(accent.red() * 0.7 + window.red() * 0.3), int(accent.green() * 0.7 + window.green() * 0.3),
                                              int(accent.blue() * 0.7 + window.blue() * 0.3))
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.setPen(QPen(QColor(0, 0, 0), 1))                                   # a single black line on the very outside
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 3, 3)
        painter.setPen(QPen(colour, width))                                        # the accent frame just inside it
        half = 1.0 + width / 2.0
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(half, half, -half, -half), 2.5, 2.5)
        painter.end()


class SlimTitle(QWidget):
    """Thin title bar for a QDockWidget: name, float, close. Right-click: opacity of the floating window."""

    def __init__(self, dock: QDockWidget):
        super().__init__(dock)
        self.dock = dock
        row = QHBoxLayout(self)
        row.setContentsMargins(self.GRIP_W + 4, 1, 2, 1)
        row.setSpacing(2)
        self.label = QLabel(dock.windowTitle())
        font = self.label.font()
        font.setPointSizeF(max(7.0, font.pointSizeF() * 0.85))
        font.setBold(True)
        self.label.setFont(font)
        row.addWidget(self.label, 1)
        features = dock.features()
        buttons = []
        if features & QDockWidget.DockWidgetFeature.DockWidgetFloatable:
            buttons.append(("⧉", "Detach into its own window (or drag the title bar, or double-click it); click again to dock", self._toggle_float))
        if features & QDockWidget.DockWidgetFeature.DockWidgetClosable:
            buttons.append(("✕", "Close (the View menu brings it back)", dock.close))
        for text, tip, handler in buttons:
            button = QToolButton()
            button.setText(text)
            button.setToolTip(tip)
            button.setAutoRaise(True)
            button.setFixedSize(18, 16)
            button.clicked.connect(lambda checked=False, h=handler: h())
            row.addWidget(button)
        dock.windowTitleChanged.connect(self.label.setText)
        self.setCursor(Qt.CursorShape.SizeAllCursor)
        if dock.findChild(DockOutline) is None:
            DockOutline(dock)
        dock.topLevelChanged.connect(lambda _floating=False: self._outline_update())

    GRIP_W = 12

    def _hot(self, on: bool) -> None:
        """The dock border turns to the accent colour while the mouse is on the title bar (the theme's QDockWidget[hot="true"] rule)."""
        if bool(self.dock.property("hot")) == on:
            return
        self.dock.setProperty("hot", on)               # painted by us only: no style repolish here (it ran on every mouse enter / leave while a dock was dragged)
        self._outline_update()
        self.update()

    def _outline_update(self) -> None:
        outline = self.dock.findChild(DockOutline)
        if outline is not None:
            outline.update()
        frame = self.dock.widget()
        if isinstance(frame, DockFrame):
            frame.update()

    def enterEvent(self, event) -> None:
        self._hot(True)

    def leaveEvent(self, event) -> None:
        self._hot(False)

    def paintEvent(self, event) -> None:
        """Grip dots at the left (the usual "drag me" mark) and a line under the bar that lights up with the mouse."""
        try:
            import themes
            tokens = themes.tokens()
            accent, window, alt = frame_colour(tokens), QColor(tokens["window"]), QColor(tokens["alt"])
        except Exception:
            accent, window, alt = QColor("#3daee9"), QColor("#31363b"), QColor("#3b4045")
        hot = bool(self.dock.property("hot"))
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor(accent.red(), accent.green(), accent.blue(), 46) if hot else alt)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(accent)
        cy = self.height() / 2.0
        for column in range(2):
            for row in range(3):
                painter.drawEllipse(QPointF(5 + column * 4, cy + (row - 1) * 4), 1.2, 1.2)
        painter.fillRect(0, self.height() - 2, self.width(), 2, accent if (hot or self.dock.isFloating()) else QColor(accent.red(), accent.green(), accent.blue(), 110))
        painter.end()

    def _toggle_float(self) -> None:
        self.dock.setFloating(not self.dock.isFloating())

    def mouseDoubleClickEvent(self, event) -> None:
        self._toggle_float()

    def contextMenuEvent(self, event) -> None:
        menu = QMenu(self)
        float_action = menu.addAction("Dock" if self.dock.isFloating() else "Float")
        opacity = menu.addMenu("Opacity (floating)")
        actions = {opacity.addAction(f"{pct} %"): pct for pct in OPACITIES}
        chosen = menu.exec(event.globalPos())
        if chosen is float_action:
            self._toggle_float()
        elif chosen in actions:
            set_opacity(self.dock, actions[chosen] / 100.0)


def _settings() -> QSettings:
    return QSettings("KeyLabGrandOrgue", "Docks")


def set_opacity(dock: QDockWidget, value: float) -> None:
    _settings().setValue("opacity/" + dock.objectName(), value)
    apply_opacity(dock)


def apply_opacity(dock: QDockWidget) -> None:
    try:
        value = float(str(_settings().value("opacity/" + dock.objectName(), 1.0)))
    except (TypeError, ValueError):
        value = 1.0
    dock.setWindowOpacity(value if dock.isFloating() else 1.0)


def dock_in(window: QMainWindow, widget: QWidget, title: str, name: str,
            area: Qt.DockWidgetArea = Qt.DockWidgetArea.BottomDockWidgetArea, key: str = "") -> QDockWidget:
    """Dock `widget` in `window`. `name` must be unique and stable (it is how the saved layout finds the dock)."""
    dock = QDockWidget(title, window)
    dock.setObjectName(name)
    dock.setWidget(DockFrame(widget, dock))
    dock.setTitleBarWidget(SlimTitle(dock))
    dock.setAllowedAreas(Qt.DockWidgetArea.AllDockWidgetAreas)
    dock.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetClosable | QDockWidget.DockWidgetFeature.DockWidgetMovable
                     | QDockWidget.DockWidgetFeature.DockWidgetFloatable)
    window.addDockWidget(area, dock)
    for action in window.menuBar().actions():
        menu = action.menu()
        if isinstance(menu, QMenu) and action.text().replace("&", "") == "View":
            menu.addSeparator()
            menu.addAction(dock.toggleViewAction())
            break
    dock.topLevelChanged.connect(lambda _floating=False: apply_opacity(dock))
    if key:
        settings = _settings()
        saved = settings.value(key)
        if saved:
            try:
                window.restoreState(saved)
            except Exception:
                pass
        pending: list[Any] = []

        def save() -> None:
            pending.clear()
            settings.setValue(key, window.saveState())

        def later(*_args: Any) -> None:
            if not pending:
                pending.append(1)
                QTimer.singleShot(400, save)

        dock.dockLocationChanged.connect(later)
        dock.topLevelChanged.connect(later)
        dock.visibilityChanged.connect(later)
    apply_opacity(dock)
    return dock
