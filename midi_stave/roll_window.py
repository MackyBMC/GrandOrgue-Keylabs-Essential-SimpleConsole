"""Piano roll as its own window: tools, snap, zoom, edit / select / view menus, note names on the notes, a bar ruler, an overview
strip, a keyboard and a velocity lane that all share two scroll bars (one horizontal, one vertical).

CHANGELOG
2026-11-29  Key tips (v2.0.9-104): View > Show key tips when a modifier is held; key_tips() rows for keyboard edit mode.
2026-11-29  Keyboard editing (v2.0.9-101): Edit > Keyboard edit mode (Ctrl+K); Space, Delete and the Shift / Ctrl arrow shortcuts follow the mode.
2026-11-29  View: "Hear notes when clicked" (roll notes and the velocity lane), "Centre on a track when it is selected" + centre_on_voice() (v2.0.9-99).
2026-11-29  View > Mouse cursor writes the app-wide cursor settings (shared with the main window's View > Mouse cursors...).
2026-11-29  View: "Faded notes" opacity 10-80 % and colour (track colours / grey / choose), "Show only the quantised notes (view only)" (v2.0.9-94).
2026-11-28  View > "Lock the key height": the key height can no longer change (key slider, Alt+Up / Down, Alt+wheel and the automatic fit on load are all frozen) until it is unticked.
2026-11-28  View > Mouse cursor (size 16-32, colours light / dark / accent) and "Note text follows the key height".
2026-11-28  Edit menu regrouped (clipboard, Move selection, Timing and length, mute, space) with FL-Studio-like keys: Duplicate Ctrl+B, Octave up / down Ctrl+Up / Down, Shift+arrows nudge / semitone. Keys taller / shorter moved to Alt+Up / Alt+Down; Shape MIDI timing is Ctrl+Alt+Q (it shared Ctrl+Q with Snap the starts).
2026-11-28  The MIDI transport tool bar gets an objectName (Qt could not save the window state: "objectName not set for QToolBar").
2026-11-28  Changelog labels of the module split now use the v2.0.9 patch numbers (comments only, no code change).
2026-11-28  Fix: key-height zoom (Ctrl+Up / Ctrl+Down, the key slider) also sets ROW in the module that draws the roll (roll_widgets); since the split the notes kept their size.
2026-11-25  File > Open MIDI / take... (shared picker).
2026-11-25  A newly loaded file is zoomed (key height) and centred so all its notes are visible; no scrolling down from C9.
2026-11-23  Tool bar: compact tempo control (one row), 18 px icons; a new file scrolls so bar 1 sits at the keys (no empty lead-in).
2026-11-15  Import MIDI / MusicXML is Ctrl+Shift+I (Ctrl+M now belongs to the main window's Mixer).
2026-11-13  FL-style snapping: snap is ON by default and new option "Note length" (snap to the New note length); placing, moving and both ends of a note
            snap live while you drag; hold Alt for free (unsnapped) placing / moving / resizing. Status line says so.
2026-11-12  Fix: RollWindow uses the module its Stave came from (inside the bridge `import midi_stave` found the midi_stave folder: "no attribute PianoKeys").
2026-11-12  install_transport(): the shared MIDI transport bar on top of the roll (main app only).
2026-10-25  New: the roll moved out of the main window into this pop-up.
2026-10-26  Keys taller / shorter = Ctrl+Up / Ctrl+Down, wheel zoom reversible and centred, grid fills the window, saved layouts (Layout menu).
2026-10-26  Edit > Shape MIDI timing.
2026-10-26  Renamed MIDI Track / Piano Roll Editor; track list panel (track_panel.py): active track, show, names, channel, add / remove.
"""
import json
import sys
from PySide6.QtCore import QByteArray, QRectF, QSettings, QSize, Qt, QTimer
from PySide6.QtGui import QAction, QActionGroup, QColor, QKeySequence, QPainter, QPen, QShortcut
from PySide6.QtWidgets import (QComboBox, QGridLayout, QLabel, QMainWindow, QScrollBar, QSlider, QSpacerItem, QToolBar,
                               QWidget)

SNAPS = (("Off", 0), ("Bar", -1), ("1 beat", 1.0), ("1/2 beat", 0.5), ("1/4 beat", 0.25), ("1/8 beat", 0.125),
         ("1/3 beat (triplet)", 1 / 3), ("1/6 beat (triplet)", 1 / 6), ("Score grid (Smallest note)", None), ("Note length (New note length)", -2))
SCORE_GRID_INDEX = 8                      # the default snap; "Note length" follows the New note length box


class Ruler(QWidget):
    """Bar numbers and beat ticks above the roll; click a bar to select it."""

    def __init__(self, stave):
        super().__init__()
        self.stave = stave
        self.setFixedHeight(22)

    def paintEvent(self, event):
        st, roll = self.stave, self.stave.roll
        p = QPainter(self)
        pal = self.palette()
        p.fillRect(self.rect(), pal.window())
        if not st.notes or not roll.bar_items:
            return
        accent = pal.highlight().color()
        for i, item in enumerate(roll.bar_items):
            x = roll.mapFromScene(item.x(), 0).x()
            if x < -50 or x > self.width() + 50:
                continue
            nxt = roll.bar_items[i + 1].x() if i + 1 < len(roll.bar_items) else item.x()
            p.setPen(QPen(accent if i == st.selected_bar else pal.text().color(), 1))
            p.drawLine(x, 4, x, self.height())
            if nxt > item.x() and i < st.barmap.bar_count:
                p.drawText(x + 4, 14, str(i + 1))
                beats = st.barmap.beats[i]
                p.setPen(QPen(QColor(128, 138, 150, 140), 1))
                width = roll.mapFromScene(nxt, 0).x() - x
                if width / max(1.0, beats) >= 9:
                    for b in range(1, int(beats)):
                        bx = x + width * b / beats
                        p.drawLine(int(bx), 14, int(bx), self.height())
        if roll.playhead is not None and roll.playhead.isVisible():
            p.setPen(QPen(QColor(255, 60, 60), 2))
            px = roll.mapFromScene(roll.playhead.line().x1(), 0).x()
            p.drawLine(px, 0, px, self.height())
        p.end()

    def mousePressEvent(self, event):
        roll = self.stave.roll
        x = roll.mapToScene(int(event.position().x()), 0).x()
        index = max(0, sum(1 for b in roll.bar_items if b.x() <= x) - 1)
        roll.barSelected.emit(index)
        roll.cursor_sec = max(0.0, x / roll.pps)
        self.update()


class Overview(QWidget):
    """The whole piece in one thin strip; the lit frame is what the roll shows. Click / drag to move there."""

    def __init__(self, stave):
        super().__init__()
        self.stave = stave
        self.setFixedHeight(34)

    def _span(self):
        st = self.stave
        end = max([n.end for n in st.notes] + [st.barmap.anchors[-1]]) if st.notes else 1.0
        return max(1.0, end)

    def paintEvent(self, event):
        st, roll = self.stave, self.stave.roll
        p = QPainter(self)
        pal = self.palette()
        p.fillRect(self.rect(), pal.base())
        if not st.notes:
            return
        span, w, h = self._span(), self.width(), self.height()
        lo, hi = min(n.pitch for n in st.notes), max(n.pitch for n in st.notes)
        rng = max(12, hi - lo)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(140, 170, 190, 170))
        for n in st.notes:
            x = n.start / span * w
            y = h - 4 - (n.pitch - lo) / rng * (h - 8)
            p.drawRect(QRectF(x, y, max(1.0, (n.end - n.start) / span * w), 2))
        view_l = roll.horizontalScrollBar().value() / roll.pps / span * w
        view_w = roll.viewport().width() / roll.pps / span * w
        accent = QColor(pal.highlight().color())
        p.setBrush(QColor(accent.red(), accent.green(), accent.blue(), 45))
        p.setPen(QPen(accent, 1.5))
        p.drawRect(QRectF(view_l, 1, max(6.0, view_w), h - 2))
        p.end()

    def _go(self, event):
        roll = self.stave.roll
        t = event.position().x() / max(1, self.width()) * self._span()
        bar = roll.horizontalScrollBar()
        bar.setValue(int(t * roll.pps - roll.viewport().width() / 2))

    mousePressEvent = mouseMoveEvent = _go


class RollWindow(QMainWindow):
    def install_transport(self, widget):
        from PySide6.QtWidgets import QToolBar
        bar = QToolBar("MIDI transport")
        bar.setObjectName("rollTransport")
        bar.setMovable(False)
        bar.addWidget(widget)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, bar)

    def __init__(self, stave):
        super().__init__(stave)
        import sys
        M = sys.modules[type(stave).__module__]          # the module the Stave class came from (a bare `import midi_stave` finds the folder when run from the bridge)
        self.M, self.stave = M, stave
        self.setWindowFlag(Qt.WindowType.Window, True)
        self.setWindowTitle("MIDI Track / Piano Roll Editor")
        self.settings = QSettings("KeyLabGrandOrgue", "MidiStave")
        self.resize(1100, 640)
        geo = self.settings.value("roll_geometry")
        if geo:
            self.restoreGeometry(geo)
        roll = stave.roll
        stave.keys, stave.velocity_lane = M.PianoKeys(stave), M.VelocityLane(stave)
        self.ruler, self.overview = Ruler(stave), Overview(stave)
        self.hbar, self.vbar = QScrollBar(Qt.Orientation.Horizontal), QScrollBar(Qt.Orientation.Vertical)
        root = QWidget()
        grid = QGridLayout(root)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(0)
        self.lane_label = QLabel(" Velocity")
        self.lane_label.setFixedWidth(46)
        self.lane_label.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)
        grid.addWidget(self.overview, 0, 1)
        grid.addWidget(self.ruler, 1, 1)
        grid.addWidget(stave.keys, 2, 0)
        grid.addWidget(roll, 2, 1)
        grid.addWidget(self.vbar, 2, 2)
        grid.addWidget(self.lane_label, 3, 0)
        grid.addWidget(stave.velocity_lane, 3, 1)
        grid.addWidget(self.hbar, 4, 1)
        grid.setColumnStretch(1, 1)
        grid.setRowStretch(2, 1)
        self.setCentralWidget(root)
        # one pair of scroll bars drives the roll, ruler, overview, keys and lane
        hs, vs = roll.horizontalScrollBar(), roll.verticalScrollBar()
        hs.rangeChanged.connect(self.hbar.setRange)
        vs.rangeChanged.connect(self.vbar.setRange)
        hs.valueChanged.connect(self.hbar.setValue)
        vs.valueChanged.connect(self.vbar.setValue)
        self.hbar.valueChanged.connect(hs.setValue)
        self.vbar.valueChanged.connect(vs.setValue)
        for bar_roll, bar_mine in ((hs, self.hbar), (vs, self.vbar)):
            bar_roll.rangeChanged.connect(lambda lo, hi, b=bar_roll, m=bar_mine: m.setPageStep(b.pageStep()))
        hs.valueChanged.connect(lambda _v: (self.ruler.update(), self.overview.update()))
        roll.hoverInfo.connect(lambda text: self.statusBar().showMessage(text))
        import track_panel
        self.tracks = track_panel.TrackPanel(stave, self)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.tracks)
        self.tracks.setMinimumWidth(260)
        self._build_tools()
        self._build_menus()
        self.statusBar().showMessage("Select a tool above. Wheel = up / down, Shift + wheel = sideways, Ctrl + wheel = zoom time, Alt + wheel = zoom keys. Notes snap to the grid: hold Alt for free placing / moving / resizing.")
        self.refresh_timer = QTimer(self)
        self.refresh_timer.setInterval(120)
        self.refresh_timer.timeout.connect(self._tick)
        self.refresh_timer.start()
        self._shortcuts()
        try:
            last = json.loads(self.settings.value("roll_last", "") or "{}")
            if last:
                QTimer.singleShot(0, lambda: self.apply_layout(last))
        except ValueError:
            pass

    # ---- bars
    def _tick(self):
        if self.isVisible():
            self.ruler.update()
            self.overview.update()
            st = self.stave
            t = st.pos_hook() if st.pos_hook else None
            beat = t * st.barmap.average_bpm() / 60.0 if t is not None else 0
            self.time_label.setText(f"  bar {st.barmap.bar_of_beat(beat) + 1}  " if t is not None else "  ")

    def _build_tools(self):
        st, M = self.stave, self.M
        bar = QToolBar("Tools")
        bar.setObjectName("rollTools")
        bar.setMovable(False)
        bar.setIconSize(QSize(18, 18))
        self.addToolBar(bar)
        self.tool_group = QActionGroup(self)
        self.tool_actions = {}
        from chrome import icon as make_icon
        for kind, text, tip, key in (("select", "Select", "Select / move / resize notes (V)", "V"),
                                     ("add", "Draw", "Draw notes: click to add, drag the note ends to resize (D)", "D"),
                                     ("erase", "Erase", "Erase notes (E)", "E"),
                                     ("slice", "Slice", "Slice a note in two where you click (S)", "S"),
                                     ("mute", "Mute", "Mute / unmute notes (M)", "M")):
            act = QAction(text, self)
            if kind in ("select", "add", "erase"):
                act.setIcon(make_icon(kind, st.palette().windowText().color(), 22))
            act.setToolTip(tip)
            act.setCheckable(True)
            act.setShortcut(QKeySequence(key))
            act.triggered.connect(lambda _=False, k=kind: self.set_tool(k))
            self.tool_group.addAction(act)
            bar.addAction(act)
            self.tool_actions[kind] = act
        self.tool_actions["select"].setChecked(True)
        bar.addSeparator()
        bar.addWidget(QLabel(" Snap "))
        self.snap_box = QComboBox()
        for label, value in SNAPS:
            self.snap_box.addItem(label, value)
        self.snap_box.setCurrentIndex(SCORE_GRID_INDEX)
        self.snap_box.currentIndexChanged.connect(self._snap_changed)
        bar.addWidget(self.snap_box)
        bar.addWidget(QLabel("  Note length "))
        bar.addWidget(self._shared_combo(st.new_len))
        st.new_len.currentIndexChanged.connect(lambda _i: self._snap_changed() if self.snap_box.currentData() == -2 else None)
        bar.addSeparator()
        bar.addWidget(QLabel(" Time "))
        self._zoom_timer = QTimer(self)                 # the roll is redrawn once the slider rests (not at every step of a drag)
        self._zoom_timer.setSingleShot(True)
        self._zoom_timer.timeout.connect(self._apply_zoom)
        self._pending_pps: float | None = None
        self._pending_row: int | None = None
        self.h_zoom = QSlider(Qt.Orientation.Horizontal)
        self.h_zoom.setRange(8, 600)
        self.h_zoom.setValue(int(st.roll.pps))
        self.h_zoom.setFixedWidth(110)
        self.h_zoom.valueChanged.connect(self._set_pps)
        bar.addWidget(self.h_zoom)
        bar.addSeparator()
        from tempo_control import TempoControl
        self.tempo_control = TempoControl(st.tempo_controller, self)
        self.tempo_control.set_compact(str(QSettings("KeyLabGrandOrgue", "Tempo").value("compact_roll", "true")) == "true", save=False)
        bar.addWidget(self.tempo_control)
        bar.addWidget(QLabel(" Keys "))
        self.v_zoom = QSlider(Qt.Orientation.Horizontal)
        self.v_zoom.setRange(3, 40)
        self.v_zoom.setValue(M.ROW)
        self.v_zoom.setFixedWidth(80)
        self.v_zoom.valueChanged.connect(self._set_row)
        bar.addWidget(self.v_zoom)
        bar.addSeparator()
        for text, handler, tip in (("Play", st.play_on_organ, "Play on the organ from where it paused (Space)"),
                                   ("Pause", st.pause_on_organ, "Pause"), ("Stop", st.stop_on_organ, "Stop and rewind")):
            act = QAction(text, self)
            act.setToolTip(tip)
            act.triggered.connect(lambda _=False, h=handler: h())
            bar.addAction(act)
        audition = QAction("Audition", self)
        audition.setCheckable(True)
        audition.setToolTip("Click or drag on the roll: hear the notes under the line, on the manuals the tracks are mapped to, "
                            "for as long as the button is held")
        audition.toggled.connect(st.set_audition_mode)
        bar.addAction(audition)
        self.audition_action = audition
        self.time_label = QLabel("  ")
        bar.addWidget(self.time_label)

    def _shared_combo(self, source):
        box = QComboBox()
        box.addItems([source.itemText(i) for i in range(source.count())])
        box.setCurrentText(source.currentText())
        box.currentTextChanged.connect(source.setCurrentText)
        source.currentTextChanged.connect(box.setCurrentText)
        return box

    def _snap_changed(self):
        st = self.stave
        value = self.snap_box.currentData()
        st.snap.setChecked(value != 0)
        if value == -1:
            value = st.barmap.beats[0] if st.barmap.bar_count else 4.0
        elif value == -2:
            value = dict(st.LENGTHS).get(st.new_len.currentText(), 1.0)
        st.roll_snap = value or None
        st.refresh_roll(keep_view=True)

    def _set_pps(self, value):
        self._pending_pps = float(value)
        self._zoom_timer.start(110)

    def _set_row(self, value):
        self._pending_row = int(value)
        self._zoom_timer.start(110)

    def _apply_zoom(self):
        pps, row = self._pending_pps, self._pending_row
        self._pending_pps = self._pending_row = None
        if pps is not None:
            self.stave.roll.pps = pps
            if row is None:
                self.stave.refresh_roll(keep_view=True)
        if row is not None:
            self._apply_row(row)

    def _apply_row(self, value):
        """Change the key height, keeping the pitch in the middle of the window where it was."""
        roll, M = self.stave.roll, self.M
        vbar = roll.verticalScrollBar()
        centre = roll.top - (vbar.value() + roll.viewport().height() / 2) / max(1, M.ROW)
        M.ROW = int(value)
        setattr(sys.modules[type(roll).__module__], "ROW", M.ROW)      # RollView / NoteItem / PianoKeys read ROW in their own module (roll_widgets since v2.0.9-69)
        self.stave.refresh_roll(keep_view=True)
        vbar.setValue(int((roll.top - centre) * M.ROW - roll.viewport().height() / 2))
        self.stave.keys.update()

    key_height_locked = False

    def set_key_height_locked(self, on):
        self.key_height_locked = bool(on)
        self.v_zoom.setEnabled(not on)

    def zoom_keys(self, step):
        if self.key_height_locked:
            return
        value = max(self.v_zoom.minimum(), min(self.v_zoom.maximum(), self.v_zoom.value() + step))
        self.v_zoom.setValue(value)                    # the slider calls _set_row

    def set_tool(self, kind):
        from chrome import set_tool
        set_tool(self.stave, kind)
        if kind in self.tool_actions:
            self.tool_actions[kind].setChecked(True)

    # ---- menus
    def _menus_action(self, menu, text, handler, shortcut=None, checkable=False, checked=False):
        act = QAction(text, self)
        if shortcut:
            act.setShortcut(QKeySequence(shortcut))
        if checkable:
            act.setCheckable(True)
            act.setChecked(checked)
            act.toggled.connect(handler)
        else:
            act.triggered.connect(lambda _=False: handler())
        menu.addAction(act)
        return act

    def _apply_fade(self):
        """Faded-note opacity and colour from the saved choices (class settings shared by every note and shadow)."""
        st = self.stave
        try:
            opacity = max(0.05, min(1.0, float(st.settings.value("fade_opacity", 0.4))))
        except (TypeError, ValueError):
            opacity = 0.4
        text = str(st.settings.value("fade_colour", "") or "")
        colour = QColor(text) if text and QColor(text).isValid() else None
        self.M.NoteItem.dim_opacity = opacity
        self.M.NoteItem.dim_colour = colour
        st.roll.DIM_OPACITY = opacity

    def _fade_menu(self, menu):
        st = self.stave
        self._apply_fade()
        group = QActionGroup(self)
        current = round(self.M.NoteItem.dim_opacity * 100)
        level = menu.addMenu("Opacity of faded notes")
        for pct in (10, 20, 30, 40, 50, 60, 70, 80):
            act = QAction(f"{pct} %", self, checkable=True)
            act.setChecked(pct == current)
            act.triggered.connect(lambda _=False, v=pct: (st.settings.setValue("fade_opacity", v / 100.0), self._apply_fade(), st.refresh_roll(True)))
            group.addAction(act)
            level.addAction(act)
        colours = menu.addMenu("Colour of faded notes")
        group2 = QActionGroup(self)
        saved = str(st.settings.value("fade_colour", "") or "")
        for title, value in (("Each track's own colour", ""), ("Grey", "#8a8f98"), ("Light grey", "#c4c8cf"), ("Dark grey", "#5a5f68")):
            act = QAction(title, self, checkable=True)
            act.setChecked(saved == value)
            act.triggered.connect(lambda _=False, v=value: (st.settings.setValue("fade_colour", v), self._apply_fade(), st.refresh_roll(True)))
            group2.addAction(act)
            colours.addAction(act)
        pick = QAction("Choose a colour...", self)

        def choose():
            from PySide6.QtWidgets import QColorDialog
            chosen = QColorDialog.getColor(QColor(saved) if saved else QColor("#8a8f98"), self, "Colour of faded notes")
            if chosen.isValid():
                st.settings.setValue("fade_colour", chosen.name())
                self._apply_fade()
                st.refresh_roll(True)
        pick.triggered.connect(lambda _=False: choose())
        colours.addAction(pick)

    def _build_menus(self):
        st, roll = self.stave, self.stave.roll
        a = self._menus_action
        m = self.menuBar().addMenu("&File")
        a(m, "Open MIDI / take...", st.open_dialog, "Ctrl+O")
        a(m, "Import MIDI / MusicXML...", st.open_dialog, "Ctrl+Shift+I")
        a(m, "New blank score...", st.new_blank, "Ctrl+N")
        a(m, "Save as MIDI...", st.save_edited_midi, "Ctrl+S")
        a(m, "Export score as PDF...", st.export_pdf)
        m.addSeparator()
        a(m, "Close roll", self.close)
        m = self.menuBar().addMenu("&Edit")
        a(m, "Undo", st.undo, "Ctrl+Z")
        a(m, "Redo", st.redo, "Ctrl+Y")
        m.addSeparator()
        a(m, "Cut", lambda: st.copy_notes(True), "Ctrl+X")
        a(m, "Copy", st.copy_notes, "Ctrl+C")
        a(m, "Paste (at the last click / selected bar)", st.paste_notes, "Ctrl+V")
        a(m, "Duplicate", lambda: st.duplicate_notes(st.selected_notes()), "Ctrl+B")
        a(m, "Delete", lambda: st.key_editor.delete() if st.key_editor.on else st.delete_notes(st.selected_notes()), "Del")
        self.edit_mode_action = a(m, "Keyboard edit mode (cursor, Space writes, ? lists keys)", st.key_editor.set_on, "Ctrl+K", checkable=True)
        st.key_editor.on_change = self.edit_mode_action.setChecked
        m.addSeparator()
        mv = m.addMenu("Move selection")
        a(mv, "Nudge left by one snap step", lambda: self._arrow(Qt.Key.Key_Left, False, True, lambda: st.shift_selected(-1)), "Shift+Left")
        a(mv, "Nudge right by one snap step", lambda: self._arrow(Qt.Key.Key_Right, False, True, lambda: st.shift_selected(1)), "Shift+Right")
        a(mv, "Semitone up", lambda: self._arrow(Qt.Key.Key_Up, False, True, lambda: st.transpose_selected(1)), "Shift+Up")
        a(mv, "Semitone down", lambda: self._arrow(Qt.Key.Key_Down, False, True, lambda: st.transpose_selected(-1)), "Shift+Down")
        a(mv, "Octave up", lambda: self._arrow(Qt.Key.Key_Up, True, False, lambda: st.transpose_selected(12)), "Ctrl+Up")
        a(mv, "Octave down", lambda: self._arrow(Qt.Key.Key_Down, True, False, lambda: st.transpose_selected(-12)), "Ctrl+Down")
        tm = m.addMenu("Timing and length")
        a(tm, "Shape MIDI timing (quantise, swing, humanise, legato)...", st.open_shape, "Ctrl+Alt+Q")
        a(tm, "Snap the starts to the grid", st.quantise_starts, "Ctrl+Q")
        a(tm, "Discard lengths (one snap step each)", st.discard_lengths, "Shift+D")
        a(tm, "Legato (run on to the next start)", st.legato_selected, "Ctrl+L")
        a(m, "Mute selected", lambda: st.set_mute(st.selected_notes(), True), "Alt+M")
        a(m, "Unmute selected", lambda: st.set_mute(st.selected_notes(), False), "Shift+Alt+M")
        m.addSeparator()
        a(m, "Insert a bar of space here", st.insert_space, "Ctrl+I")
        a(m, "Add 4 bars at the end", lambda: st.add_bars(4))
        m = self.menuBar().addMenu("&Select")
        a(m, "All", lambda: st.select_all_notes("all"), "Ctrl+A")
        a(m, "None", lambda: st.select_all_notes("none"), "Ctrl+Shift+A")
        a(m, "Invert", lambda: st.select_all_notes("invert"), "Ctrl+Shift+I")
        a(m, "Same pitch as the selection", lambda: st.select_all_notes("pitch"))
        a(m, "Everything in the selected bar", lambda: st.select_all_notes("bar"))
        a(m, "Everything from here on", lambda: st.select_all_notes("after"))
        m = self.menuBar().addMenu("&View")
        import key_tips
        key_tips.menu_action(m)
        a(m, "Note names on the notes", lambda on: (setattr(self.M.NoteItem, "show_labels", on), roll.viewport().update()), checkable=True, checked=True)
        a(m, "Note text follows the key height (off: fixed size)", lambda on: (setattr(self.M.NoteItem, "flow_text", on), roll.viewport().update()), checkable=True, checked=False)
        cur = m.addMenu("Mouse cursor")
        import tool_cursors
        pref = tool_cursors.prefs()
        a(cur, "Use the drawn cursors", lambda on: (tool_cursors.set_pref("enabled", bool(on)), self.set_tool(st.tool)), checkable=True, checked=pref["enabled"])
        for title, key, values in (("Size", "size", tool_cursors.SIZES), ("Colours", "palette", tuple(tool_cursors.PALETTES))):
            sub = cur.addMenu(title)
            group = QActionGroup(self)
            for value in values:
                act = QAction(str(value), self, checkable=True)
                act.setChecked(pref[key] == value)
                act.triggered.connect(lambda _=False, k=key, v=value: (tool_cursors.set_pref(k, v), self.set_tool(st.tool)))
                group.addAction(act)
                sub.addAction(act)
        a(m, "Hear notes when clicked (roll and velocity lane)", lambda on: (setattr(roll, "hear_clicks", on), st.settings.setValue("hear_clicks", on)), checkable=True,
          checked=str(st.settings.value("hear_clicks", "true")).lower() != "false")
        roll.hear_clicks = str(st.settings.value("hear_clicks", "true")).lower() != "false"
        a(m, "Centre the roll on a track when it is selected", lambda on: (setattr(self, "centre_on_select", on), st.settings.setValue("centre_track", on)), checkable=True,
          checked=str(st.settings.value("centre_track", "true")).lower() != "false")
        self.centre_on_select = str(st.settings.value("centre_track", "true")).lower() != "false"
        a(m, "Lock the key height", self.set_key_height_locked, checkable=True, checked=False)
        a(m, "Show the score's quantised notes as shadows", lambda on: (setattr(roll, "show_ghosts", on), st.refresh_roll(True)), checkable=True, checked=True)
        a(m, "Colour notes by track", lambda on: (setattr(roll, "colour_by_track", on), st.refresh_roll(True)), checkable=True, checked=True)
        fade = m.addMenu("Faded notes")
        self._fade_menu(fade)
        a(m, "Show only the quantised notes (view only)", lambda on: (setattr(roll, "only_quantised", on), st.refresh_roll(True)), checkable=True, checked=False)
        a(m, "Fade the notes of the other tracks", lambda on: (setattr(roll, "dim_inactive", on), st.refresh_roll(True)), checkable=True, checked=True)
        a(m, "Highlight the notes of the key", lambda on: (setattr(roll, "highlight_scale", on), st.refresh_roll(True)), checkable=True)
        a(m, "Invert the row shading", lambda on: (setattr(roll, "invert_grid", on), st.refresh_roll(True)), checkable=True)
        grid = m.addMenu("Grid lines")
        group = QActionGroup(self)
        self.grid_acts = {}
        for label, mode in (("None", "none"), ("Bars", "bars"), ("Beats", "beats"), ("Snap steps", "grid")):
            act = QAction(label, self, checkable=True)
            act.setChecked(mode == "grid")
            act.triggered.connect(lambda _=False, md=mode: (setattr(roll, "grid_mode", md), st.refresh_roll(True)))
            group.addAction(act)
            grid.addAction(act)
            self.grid_acts[mode] = act
        a(m, "Velocity lane", lambda on: (st.velocity_lane.setVisible(on), self.lane_label.setVisible(on)), checkable=True, checked=True)
        a(m, "Overview strip", self.overview.setVisible, checkable=True, checked=True)
        a(m, "Follow the music while playing", lambda on: setattr(roll, "follow", on), checkable=True, checked=True)
        m = self.menuBar().addMenu("&Zoom")
        a(m, "Time in", lambda: self.h_zoom.setValue(int(self.h_zoom.value() * 1.3)), "Ctrl+=")
        a(m, "Time out", lambda: self.h_zoom.setValue(int(self.h_zoom.value() / 1.3)), "Ctrl+-")
        a(m, "Keys taller", lambda: self.zoom_keys(2), "Alt+Up")
        a(m, "Keys shorter", lambda: self.zoom_keys(-2), "Alt+Down")
        a(m, "Fit the whole piece", self.fit_all, "Ctrl+0")
        a(m, "Zoom to the selection", self.fit_selection, "Ctrl+Shift+0")
        self.layout_menu = self.menuBar().addMenu("&Layout")
        self.layout_menu.aboutToShow.connect(self._fill_layout_menu)

    def _shortcuts(self):
        QShortcut(QKeySequence(Qt.Key.Key_Space), self, self._space)

    def key_tips(self, modifier):
        """Rows for the key-tips card (key_tips.py): the keyboard edit mode keys, when that mode is on."""
        import key_editor
        return key_editor.TIPS.get(modifier, []) if self.stave.key_editor.on else []

    def _space(self):
        """Space plays / stops; in keyboard edit mode it confirms the note and adds the next one instead (P plays)."""
        if self.stave.key_editor.on:
            self.stave.key_editor.write_note()
        else:
            self.stave.toggle_play()

    def _arrow(self, key, ctrl, shift, otherwise):
        """Edit-menu arrow shortcuts: cursor / selection moves in keyboard edit mode, the usual note move otherwise."""
        if not self.stave.key_editor.arrow(key, ctrl, shift):
            otherwise()

    def fit_all(self):
        st = self.stave
        if st.notes:
            end = max(n.end for n in st.notes) + 0.5
            self.h_zoom.setValue(max(8, min(600, int(self.stave.roll.viewport().width() / end))))
            self.stave.roll.horizontalScrollBar().setValue(self._bar1_scroll())

    def _bar1_scroll(self):
        st = self.stave
        try:
            return max(0, int(st.barmap.anchors[0] * st.roll.pps) - 8)
        except Exception:
            return 0

    centre_on_select = True

    def centre_on_voice(self, key):
        """Scroll the roll vertically so the pitch range of one track (track, channel) sits in the middle of the window."""
        st, roll = self.stave, self.stave.roll
        pitches = [n.pitch for n in st.notes if (n.track, n.ch) == tuple(key)]
        if not pitches:
            return
        middle = (min(pitches) + max(pitches)) / 2.0
        row = self.M.ROW
        target = (roll.top - middle) * row + row / 2.0 - roll.viewport().height() / 2.0
        bar = roll.verticalScrollBar()
        bar.setValue(int(max(bar.minimum(), min(bar.maximum(), target))))

    def fit_selection(self):
        notes = self.stave.selected_notes()
        if not notes:
            return
        a, b = min(n.start for n in notes), max(n.end for n in notes)
        roll = self.stave.roll
        self.h_zoom.setValue(max(8, min(600, int(roll.viewport().width() / max(0.3, b - a + 0.4)))))
        roll.horizontalScrollBar().setValue(int((a - 0.1) * roll.pps))
        roll.verticalScrollBar().setValue(int((roll.top - max(n.pitch for n in notes) - 3) * self.M.ROW))

    def center_on_notes(self):
        """Zoom the keys so every note is visible and centre on them (a newly loaded file; the roll no longer opens at C9)."""
        st, roll = self.stave, self.stave.roll
        if not st.notes:
            return
        height = roll.viewport().height()
        if height < 60:                                          # not laid out yet (hidden tab): fit when it is shown
            self._fit_pending = True
            return
        self._fit_pending = False
        if self.key_height_locked:
            return
        lo, hi = min(n.pitch for n in st.notes), max(n.pitch for n in st.notes)
        row = max(self.v_zoom.minimum(), min(self.v_zoom.maximum(), int(height / (hi - lo + 6))))
        if row != self.M.ROW:
            self.v_zoom.setValue(row)                            # the slider re-draws the roll at the new key height
        mid = (lo + hi) / 2.0
        roll.verticalScrollBar().setValue(int((roll.top - mid) * self.M.ROW - roll.viewport().height() / 2))

    def showEvent(self, event):
        super().showEvent(event)
        if getattr(self, "_fit_pending", False):
            QTimer.singleShot(80, self.center_on_notes)

    # ---- layouts: zoom, snap, grid, panels, window and toolbar arrangement
    TOGGLES = (("Note names on the notes", "labels"), ("Show the score's quantised notes as shadows", "ghosts"),
               ("Highlight the notes of the key", "scale"), ("Colour notes by track", "bytrack"), ("Fade the notes of the other tracks", "fade"), ("Invert the row shading", "invert"),
               ("Velocity lane", "lane"), ("Overview strip", "overview"), ("Follow the music while playing", "follow"))

    def _toggle_actions(self):
        found = {}
        for act in self.findChildren(QAction):
            for text, key in self.TOGGLES:
                if act.text() == text and act.isCheckable():
                    found[key] = act
        return found

    def capture_layout(self):
        roll = self.stave.roll
        centre = roll.top - (roll.verticalScrollBar().value() + roll.viewport().height() / 2) / max(1, self.M.ROW)
        return {"pps": int(roll.pps), "row": int(self.M.ROW), "snap": self.snap_box.currentIndex(), "grid": roll.grid_mode,
                "toggles": {k: a.isChecked() for k, a in self._toggle_actions().items()}, "centre_pitch": round(centre, 1),
                "geometry": bytes(self.saveGeometry().toBase64()).decode("ascii"),
                "state": bytes(self.saveState().toBase64()).decode("ascii")}

    def apply_layout(self, d):
        roll = self.stave.roll
        try:
            if "geometry" in d:
                self.restoreGeometry(QByteArray.fromBase64(d["geometry"].encode("ascii")))
            if "state" in d:
                self.restoreState(QByteArray.fromBase64(d["state"].encode("ascii")))
            if d.get("grid") in self.grid_acts:
                self.grid_acts[d["grid"]].setChecked(True)
                roll.grid_mode = d["grid"]
            for key, act in self._toggle_actions().items():
                if key in d.get("toggles", {}) and act.isChecked() != d["toggles"][key]:
                    act.setChecked(d["toggles"][key])                  # fires the menu's own handler
            if "snap" in d and 0 <= d["snap"] < self.snap_box.count():
                self.snap_box.setCurrentIndex(d["snap"])
            if "pps" in d:
                self.h_zoom.setValue(int(d["pps"]))
            if "row" in d:
                self.v_zoom.setValue(int(d["row"]))
            if "centre_pitch" in d:
                roll.verticalScrollBar().setValue(int((roll.top - d["centre_pitch"]) * self.M.ROW - roll.viewport().height() / 2))
        except (TypeError, ValueError, KeyError):
            pass

    def _layouts(self):
        try:
            data = json.loads(self.settings.value("roll_layouts", "{}") or "{}")
            return data if isinstance(data, dict) else {}
        except ValueError:
            return {}

    def _fill_layout_menu(self):
        menu = self.layout_menu
        menu.clear()
        menu.addAction("Save current layout as...", self.save_layout_as)
        menu.addSeparator()
        layouts = self._layouts()
        for name in sorted(layouts):
            menu.addAction(name, lambda n=name: self.apply_layout(self._layouts().get(n, {})))
        if layouts:
            menu.addSeparator()
            remove = menu.addMenu("Delete layout")
            for name in sorted(layouts):
                remove.addAction(name, lambda n=name: self._delete_layout(n))
        menu.addSeparator()
        menu.addAction("Default layout", lambda: self.apply_layout({"pps": 60, "row": 6, "snap": SCORE_GRID_INDEX, "grid": "grid",
                                                                     "toggles": {k: True for _t, k in self.TOGGLES if k not in ("scale", "invert")}}))

    def save_layout_as(self):
        from PySide6.QtWidgets import QInputDialog
        name, ok = QInputDialog.getText(self, "Save layout", "Name this layout (zoom, snap, grid, panels, window):")
        if ok and name.strip():
            data = self._layouts()
            data[name.strip()] = self.capture_layout()
            self.settings.setValue("roll_layouts", json.dumps(data))
            self.statusBar().showMessage(f"Layout '{name.strip()}' saved.", 4000)

    def _delete_layout(self, name):
        data = self._layouts()
        data.pop(name, None)
        self.settings.setValue("roll_layouts", json.dumps(data))

    def closeEvent(self, event):
        self.settings.setValue("roll_geometry", self.saveGeometry())
        try:
            self.settings.setValue("roll_last", json.dumps(self.capture_layout()))      # reopens exactly as you left it
        except Exception:
            pass
        super().closeEvent(event)
