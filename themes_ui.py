"""Appearance dialog: theme family, mode, accent, shape, density, text size, Qt style, icons and toolbar layout.

Opens from the console (Appearance button) and the stave editor (View > Appearance...). Every change applies live to all windows.

CHANGELOG
2026-12-01  The colour wheel restyles the app once the wheel rests (not at every mouse move) (v2.0.9-117).
2026-12-01  Background colour row (v2.0.9-112): colour profiles per mode, a colour wheel (colour_wheel.py), reset; the accent's Custom... also uses the wheel.
2026-11-25  The Layout tab is replaced by Studio (themes_studio.py): all GUI metrics, live preview, GPU / performance profile, saved to gui_metrics.yaml.
2026-11-24  Appearance dialog includes a live Layout tab with spacing, frame, margin, and column controls.
2026-10-25  New.
"""
import importlib

from PySide6.QtCore import QSize, Qt, QTimer
from PySide6.QtWidgets import (QAbstractItemView, QCheckBox, QComboBox, QDialog, QFormLayout, QGridLayout,
                               QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPushButton, QSlider, QSpinBox,
                               QStyleFactory, QTabWidget, QToolBar, QVBoxLayout, QWidget)

import colour_wheel
import themes

TB_STYLES = {"Icons only": Qt.ToolButtonStyle.ToolButtonIconOnly, "Text beside icon": Qt.ToolButtonStyle.ToolButtonTextBesideIcon,
             "Text under icon": Qt.ToolButtonStyle.ToolButtonTextUnderIcon}


def _bars(window):
    return [b for b in window.findChildren(QToolBar) if b.parent() is window]


def _key(bar):
    return bar.objectName() or bar.windowTitle()


def apply_toolbars(window):
    """Per-toolbar icon sizes and the text-under-icon style from the saved settings."""
    s = themes._settings()
    style = TB_STYLES.get(str(s.value("tb_style", "Icons only")), Qt.ToolButtonStyle.ToolButtonIconOnly)
    for bar in _bars(window):
        size = s.value("tb_size/" + _key(bar))
        if size:
            bar.setIconSize(QSize(int(size), int(size)))
        bar.setToolButtonStyle(style)


class AppearanceDialog(QDialog):
    def __init__(self, parent=None, stave=None):
        super().__init__(parent)
        self.setWindowTitle("Appearance")
        self.stave = stave
        self.resize(760, 600)
        tabs = QTabWidget()
        lay = QVBoxLayout(self)
        lay.addWidget(tabs)
        st = themes.state()

        # ---- theme
        page = QWidget()
        form = QFormLayout(page)
        self.family = QComboBox()
        self.family.addItems(list(themes.FAMILIES))
        self.family.setCurrentText(str(st["family"]))
        self.mode = QComboBox()
        for label, key in (("Light", "light"), ("Dark", "dark"), ("High contrast", "contrast")):
            self.mode.addItem(label, key)
        self.mode.setCurrentIndex(max(0, self.mode.findData(st["mode"])))
        form.addRow("Theme", self.family)
        form.addRow("Mode", self.mode)
        grid = QGridLayout()
        self.swatches = []
        reset = QPushButton("Theme default")
        reset.clicked.connect(lambda: self._set_accent(""))
        grid.addWidget(reset, 0, 0, 1, 2)
        for i, (name, colour) in enumerate(themes.ACCENTS.items()):
            b = QPushButton()
            b.setFixedSize(30, 24)
            b.setToolTip(name)
            b.setStyleSheet(f"QPushButton {{ background: {colour}; border: 2px solid transparent; border-radius: 6px; }}"
                            f"QPushButton:hover {{ border-color: white; }}")
            b.clicked.connect(lambda _=False, c=colour: self._set_accent(c))
            grid.addWidget(b, 0 if i < 5 else 1, 2 + i % 5)
        custom = QPushButton("Custom...")
        custom.clicked.connect(self._pick_accent)
        grid.addWidget(custom, 1, 0, 1, 2)
        form.addRow("Accent colour", grid)
        self.bg_host = QWidget()
        self.bg_grid = QGridLayout(self.bg_host)
        self.bg_grid.setContentsMargins(0, 0, 0, 0)
        form.addRow("Background colour", self.bg_host)
        self._fill_backgrounds()
        self.style_box = QComboBox()
        self.style_box.addItems(QStyleFactory.keys())
        self.style_box.setCurrentText(st["style"] if st["style"] in QStyleFactory.keys() else "Fusion")
        form.addRow("Qt style engine", self.style_box)
        self.detailed = QCheckBox("Apply the full theme (turn off for the plain native look of the style engine)")
        self.detailed.setChecked(bool(st["detailed"]))
        form.addRow(self.detailed)
        self.radius = QSlider(Qt.Orientation.Horizontal)
        self.radius.setRange(0, 14)
        self.radius.setValue(int(st["radius"]))
        form.addRow("Corner radius", self.radius)
        self.density = QComboBox()
        for label, v in (("Compact", 0), ("Comfortable", 1), ("Spacious", 2)):
            self.density.addItem(label, v)
        self.density.setCurrentIndex(max(0, self.density.findData(st["density"])))
        form.addRow("Density", self.density)
        self.font_scale_slider = QSlider(Qt.Orientation.Horizontal)
        self.font_scale_slider.setRange(60, 160)
        self.font_scale_slider.setValue(int(st["font"]))
        form.addRow("Text size %", self.font_scale_slider)
        tabs.addTab(page, "Theme")

        # ---- studio: every metric, live preview, GPU / performance
        from themes_studio import StudioPage
        tabs.addTab(StudioPage(), "Studio")

        # ---- icons & toolbars
        page = QWidget()
        form = QFormLayout(page)
        try:
            chrome = importlib.import_module("midi_stave.chrome")
        except ImportError:
            chrome = importlib.import_module("chrome")
        self.chrome = chrome
        s = chrome.STYLE
        self.pack = QComboBox()
        for key, label in chrome.PACK_LABELS.items():
            self.pack.addItem(label, key)
        self.look = QComboBox()
        for key, label in chrome.LOOK_LABELS.items():
            self.look.addItem(label, key)
        self.icon_size_box = QComboBox()
        for px in chrome.SIZES:
            self.icon_size_box.addItem(f"{px} px", px)

        for box, key in ((self.pack, "pack"), (self.look, "look"), (self.icon_size_box, "size")):
            box.setCurrentIndex(max(0, box.findData(s[key])))
        form.addRow("Icon pack", self.pack)
        form.addRow("Icon look", self.look)
        form.addRow("Default icon size", self.icon_size_box)
        self.tbstyle = QComboBox()
        self.tbstyle.addItems(list(TB_STYLES))
        self.tbstyle.setCurrentText(str(themes._settings().value("tb_style", "Icons only")))
        form.addRow("Toolbar buttons", self.tbstyle)
        form.addRow(QLabel("Toolbars (tick to show, drag to reorder, pick a size per toolbar):"))
        self.bar_list = QListWidget()
        self.bar_list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.bar_list.model().rowsMoved.connect(self._reorder)
        self.bar_list.currentRowChanged.connect(self._bar_selected)
        self.bar_list.itemChanged.connect(self._bar_toggled)
        form.addRow(self.bar_list)
        row = QHBoxLayout()
        self.bar_size = QSpinBox()
        self.bar_size.setRange(16, 96)
        self.bar_size.setSuffix(" px")
        self.bar_size.valueChanged.connect(self._bar_resized)
        row.addWidget(QLabel("Selected toolbar icon size"))
        row.addWidget(self.bar_size)
        row.addStretch(1)
        rb = QPushButton("Reset layout")
        rb.clicked.connect(self._reset_layout)
        row.addWidget(rb)
        form.addRow(row)
        tabs.addTab(page, "Icons && toolbars")
        self._fill_bars()

        close = QPushButton("Close")
        close.clicked.connect(self.accept)
        lay.addWidget(close, alignment=Qt.AlignmentFlag.AlignRight)

        for w in (self.family, self.mode, self.style_box, self.density):
            w.currentIndexChanged.connect(self._theme_changed)
        self.mode.currentIndexChanged.connect(lambda _i: self._fill_backgrounds())
        self.detailed.toggled.connect(self._theme_changed)
        self.radius.valueChanged.connect(self._theme_changed)
        self.font_scale_slider.sliderReleased.connect(self._theme_changed)
        self.font_scale_slider.valueChanged.connect(lambda _v: (not self.font_scale_slider.isSliderDown()) and self._theme_changed())
        for w, k in ((self.pack, "pack"), (self.look, "look"), (self.icon_size_box, "size")):
            w.currentIndexChanged.connect(lambda _i, w=w, k=k: self._icon_changed(k, w.currentData()))
        self.tbstyle.currentTextChanged.connect(self._tb_style)

    # ---- theme
    def _set_accent(self, colour):
        self._drop_live()
        themes.save(accent=colour)
        themes.apply()

    def _live(self, key):
        """Restyle the app while the wheel is dragged, once it rests (saved like the final choice; Cancel puts the old value back)."""
        timer = getattr(self, "_live_timer", None)
        if timer is None:
            timer = self._live_timer = QTimer(self)
            timer.setSingleShot(True)
            timer.timeout.connect(self._flush_live)
        def run(colour):
            self._live_pending = (key, colour)
            timer.start(160)
        return run

    def _flush_live(self):
        pending = getattr(self, "_live_pending", None)
        self._live_pending = None
        if pending:
            themes.save(**{pending[0]: pending[1]})
            themes.apply()

    def _drop_live(self):
        timer = getattr(self, "_live_timer", None)
        if timer is not None:
            timer.stop()
        self._live_pending = None

    def _pick_accent(self):
        old = str(themes.state()["accent"])
        c = colour_wheel.pick_colour(self, themes.tokens()["accent"], "Accent colour", self._live("accent"), lambda: self._set_accent(""))
        if c is None:
            self._set_accent(old)
        elif c:
            self._set_accent(c)

    def _bg_key(self):
        return "bg_" + str(self.mode.currentData())

    def _set_background(self, colour):
        self._drop_live()
        themes.save(**{self._bg_key(): colour})
        themes.apply()
        self._fill_backgrounds()

    def _pick_background(self):
        key, old = self._bg_key(), themes.background(str(self.mode.currentData()))
        c = colour_wheel.pick_colour(self, themes.tokens()["window"], "Background colour", self._live(key), lambda: self._set_background(""))
        if c is None:
            self._set_background(old)
        elif c:
            self._set_background(c)

    def _fill_backgrounds(self):
        """The profile swatches for the mode being shown (light, dark or high contrast) plus Theme default and the colour wheel."""
        while self.bg_grid.count():
            item = self.bg_grid.takeAt(0)
            widget = item.widget() if item is not None else None
            if widget is not None:
                widget.deleteLater()
        mode = str(self.mode.currentData())
        current = themes.background(mode).lower()
        default = QPushButton("Theme default")
        default.clicked.connect(lambda: self._set_background(""))
        self.bg_grid.addWidget(default, 0, 0, 1, 2)
        for i, (name, colour) in enumerate(themes.BACKGROUNDS.get(mode, {}).items()):
            b = QPushButton()
            b.setFixedSize(30, 24)
            b.setToolTip(f"{name}  {colour}")
            edge = "#ff9a1f" if colour.lower() == current else "#808080"
            b.setStyleSheet(f"QPushButton {{ background: {colour}; border: 2px solid {edge}; border-radius: 6px; }}"
                            f"QPushButton:hover {{ border-color: white; }}")
            b.clicked.connect(lambda _=False, c=colour: self._set_background(c))
            self.bg_grid.addWidget(b, i // 5, 2 + i % 5)
        wheel = QPushButton("Colour wheel...")
        wheel.clicked.connect(self._pick_background)
        self.bg_grid.addWidget(wheel, 1, 0, 1, 2)

    def _theme_changed(self, *_):
        themes.save(family=self.family.currentText(), mode=self.mode.currentData(), style=self.style_box.currentText(),
                    density=self.density.currentData(), radius=self.radius.value(), font=self.font_scale_slider.value(),
                    detailed=self.detailed.isChecked())
        themes.apply()

    # ---- icons
    def _icon_changed(self, key, value):
        if self.stave is not None:
            self.chrome.set_icon_style(self.stave, key, value)
            if key == "size":
                for bar in _bars(self.stave):
                    bar.setIconSize(QSize(value, value))
                themes._settings().remove("tb_size")
            apply_toolbars(self.stave)
            self._fill_bars()
        else:
            self.chrome.STYLE[key] = value
            self.chrome.QSettings("KeyLabGrandOrgue", "MidiStave").setValue("icon_" + key, value)

    def _tb_style(self, text):
        themes.save(tb_style=text)
        if self.stave is not None:
            apply_toolbars(self.stave)

    # ---- toolbars
    def _fill_bars(self):
        self.bar_list.blockSignals(True)
        self.bar_list.clear()
        if self.stave is not None:
            stave = self.stave
            bars = sorted(_bars(stave), key=lambda b: (stave.toolBarArea(b).value, b.y(), b.x()))
            for bar in bars:
                item = QListWidgetItem(bar.windowTitle() or _key(bar))
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Checked if bar.isVisibleTo(self.stave) else Qt.CheckState.Unchecked)
                item.setData(Qt.ItemDataRole.UserRole, bar)
                self.bar_list.addItem(item)
        self.bar_list.blockSignals(False)

    def _bar_selected(self, row):
        item = self.bar_list.item(row)
        if item is not None:
            self.bar_size.blockSignals(True)
            self.bar_size.setValue(item.data(Qt.ItemDataRole.UserRole).iconSize().width())
            self.bar_size.blockSignals(False)

    def _bar_toggled(self, item):
        item.data(Qt.ItemDataRole.UserRole).setVisible(item.checkState() == Qt.CheckState.Checked)

    def _bar_resized(self, px):
        item = self.bar_list.currentItem()
        if item is not None:
            bar = item.data(Qt.ItemDataRole.UserRole)
            bar.setIconSize(QSize(px, px))
            themes._settings().setValue("tb_size/" + _key(bar), px)

    def _reorder(self, *_):
        """Rebuild the toolbar order in the main window to match the list (toolbars of the same area keep their area)."""
        if self.stave is None:
            return
        bars = [self.bar_list.item(i).data(Qt.ItemDataRole.UserRole) for i in range(self.bar_list.count())]
        for bar in bars:
            area = self.stave.toolBarArea(bar)
            if area == Qt.ToolBarArea.NoToolBarArea:
                continue
        for first, second in zip(bars, bars[1:]):
            if self.stave.toolBarArea(first) == self.stave.toolBarArea(second):
                self.stave.insertToolBar(second, first)

    def _reset_layout(self):
        themes._settings().remove("tb_size")
        themes._settings().remove("tb_style")
        if self.stave is not None:
            self.chrome.reset_layout(self.stave)
            for bar in _bars(self.stave):
                bar.setIconSize(QSize(self.chrome.STYLE["size"], self.chrome.STYLE["size"]))
                bar.setVisible(True)
            apply_toolbars(self.stave)
            self._fill_bars()
        self.tbstyle.setCurrentText("Icons only")
