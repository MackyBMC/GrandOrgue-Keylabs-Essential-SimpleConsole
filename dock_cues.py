"""Clear frames and a detach cue for every dockable panel: each QDockWidget that has no title bar of its own gets the slim title bar of
dock_helper.SlimTitle (grip dots = "drag me", a detach button, a close button when the panel can be closed) and the theme draws a thin
coloured border around it (accent when it floats or the mouse is over it). Frames stay a few pixels wide.

CHANGELOG
2026-12-01  Every dock gets the same slim title (also after being re-parented by tiling) (v2.0.9-117).
2026-11-30  Docking fix (v2.0.9-110): a dock is dressed once per setting (not on every Show), and the repolish is deferred.
2026-11-29  Frame colour toggle (v2.0.9-109): set_accent() and the View > Panel frame > Accent colour toggle.
2026-11-29  LCD panel frame (v2.0.9-108): dock_frame setting (outline | lcd): the LCD frame can wrap any dock's content; View > Panel frame.
2026-11-29  New (v2.0.9-106): DockCues (application event filter), install(), enabled() / set_enabled(); View > Show detach cues on panels.
"""
from PySide6.QtCore import QEvent, QObject, QSettings, Qt, QTimer
from PySide6.QtWidgets import QApplication, QDockWidget, QWidget

SETTINGS = ("KeyLabGrandOrgue", "MidiStave")
MARK = "_dock_cue_title"
_installed = []


def enabled():
    return str(QSettings(*SETTINGS).value("dock_cues", "true")).lower() != "false"


def set_enabled(on):
    QSettings(*SETTINGS).setValue("dock_cues", bool(on))
    for tips in _installed:
        tips.apply_all()


def accent_enabled():
    return str(QSettings(*SETTINGS).value("dock_accent", "true")).lower() != "false"


def set_accent(on):
    QSettings(*SETTINGS).setValue("dock_accent", bool(on))
    app = QApplication.instance()
    if not isinstance(app, QApplication):
        return
    for dock in app.allWidgets():
        if isinstance(dock, QDockWidget):
            dock.setProperty("plain", not on)
            style = dock.style()
            if style is not None:
                style.unpolish(dock)
                style.polish(dock)
            for child in dock.findChildren(QWidget):
                if type(child).__name__ in ("DockOutline", "SlimTitle", "DockFrame"):
                    child.update()


def _repolish(dock):
    try:
        style = dock.style()
        if style is not None:
            style.unpolish(dock)
            style.polish(dock)
    except RuntimeError:                                       # the dock was deleted meanwhile
        pass


def frame_style():
    """"outline" (thin accent frame over the panel edge) or "lcd" (the floating LCD's frame: grey margin, accent line, darker panel, corner extender)."""
    value = str(QSettings(*SETTINGS).value("dock_frame", "outline"))
    return value if value in ("outline", "lcd") else "outline"


def set_frame_style(style):
    QSettings(*SETTINGS).setValue("dock_frame", style)
    for cues in _installed:
        cues.apply_all()


def _wrap(dock):
    """LCD style: put the dock's content into a DockFrame (marked auto, so it can be taken out again)."""
    from dock_helper import DockFrame
    inner = dock.widget()
    if inner is None or isinstance(inner, DockFrame):
        return
    dock.setWidget(None)
    frame = DockFrame(inner, dock)
    frame.auto = True
    dock.setWidget(frame)
    inner.show()
    frame.show()
    _mark(dock, True)


def _unwrap(dock):
    from dock_helper import DockFrame
    frame = dock.widget()
    if isinstance(frame, DockFrame) and frame.auto:
        inner = frame.release()
        dock.setWidget(None)
        if inner is not None:
            dock.setWidget(inner)
            inner.show()
        frame.deleteLater()
    _mark(dock, False)


def _mark(dock, lcd):
    """The theme draws no Qt border on a dock whose content has the LCD frame; the overlay outline repaints."""
    if bool(dock.property("lcd")) != lcd:
        dock.setProperty("lcd", lcd)
        QTimer.singleShot(0, lambda: _repolish(dock))             # never inside the Show event that got us here
    for child in dock.findChildren(QWidget, options=Qt.FindChildOption.FindDirectChildrenOnly):
        if type(child).__name__ == "DockOutline":
            child.update()


def decorate(dock):
    """Give one dock the slim title bar (only when it has none of its own) and, in the LCD style, the LCD frame around its content."""
    if dock.property("no_dock_cues"):
        return
    signature = f"{frame_style()}/{accent_enabled()}"
    if dock.property("_cues_sig") == signature and dock.titleBarWidget() is not None:
        return                                                   # already dressed: a re-show (docking, floating, tabs) changes nothing
    dock.setProperty("_cues_sig", signature)
    if bool(dock.property("plain")) == accent_enabled():
        dock.setProperty("plain", not accent_enabled())          # the theme's neutral floating border follows the toggle
    if dock.titleBarWidget() is None:
        from dock_helper import SlimTitle
        title = SlimTitle(dock)
        title.setProperty(MARK, True)
        dock.setTitleBarWidget(title)
    if dock.titleBarWidget() is not None and frame_style() == "lcd":
        _wrap(dock)
    else:
        _unwrap(dock)


def undecorate(dock):
    _unwrap(dock)
    title = dock.titleBarWidget()
    if title is not None and title.property(MARK):
        dock.setTitleBarWidget(None)
        title.deleteLater()
        dock.setProperty("hot", False)
        for outline in dock.findChildren(QWidget, options=Qt.FindChildOption.FindDirectChildrenOnly):
            if type(outline).__name__ == "DockOutline":
                outline.deleteLater()


def _decorate_later(dock):
    def run():
        try:
            if enabled():
                decorate(dock)
        except RuntimeError:                                     # the dock was deleted meanwhile
            pass
    QTimer.singleShot(0, run)


class DockCues(QObject):
    def eventFilter(self, obj, event):
        if isinstance(obj, QDockWidget) and enabled():
            kind = event.type()
            if kind == QEvent.Type.Show:
                decorate(obj)
            elif kind in (QEvent.Type.ParentChange, QEvent.Type.Polish) and obj.titleBarWidget() is None:
                _decorate_later(obj)                             # a dock moved into another window (tiling) or built late still gets the slim title
        return False

    def apply_all(self):
        app = QApplication.instance()
        if not isinstance(app, QApplication):
            return
        for dock in app.allWidgets():
            if isinstance(dock, QDockWidget):
                decorate(dock) if enabled() else undecorate(dock)


def install(application):
    """Once per QApplication; also decorates the docks that are already there."""
    if not _installed:
        cues = DockCues(application)
        application.installEventFilter(cues)
        _installed.append(cues)
        cues.apply_all()
    return _installed[0]


def frame_menu(menu):
    """View > Panel frame: the two looks (the LCD one has the corner extender while a panel floats)."""
    from PySide6.QtGui import QActionGroup
    sub = menu.addMenu("Panel frame")
    group = QActionGroup(sub)
    group.setExclusive(True)
    for key, text in (("outline", "Thin outline"), ("lcd", "LCD frame (grey margin, corner extender)")):
        action = sub.addAction(text)
        action.setCheckable(True)
        action.setChecked(frame_style() == key)
        group.addAction(action)
        action.triggered.connect(lambda _=False, k=key: set_frame_style(k))
    sub.addSeparator()
    accent = sub.addAction("Accent colour on the frame (off: neutral, like the LCD)")
    accent.setCheckable(True)
    accent.setChecked(accent_enabled())
    accent.toggled.connect(set_accent)
    return sub


def menu_action(menu, text="Show detach cues and frames on panels"):
    action = menu.addAction(text)
    action.setCheckable(True)
    action.setChecked(enabled())
    action.toggled.connect(set_enabled)
    return action
