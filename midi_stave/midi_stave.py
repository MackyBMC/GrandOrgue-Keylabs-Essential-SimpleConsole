"""
CHANGELOG
2026-12-18  Terms of use (v2.1.1-13): main() asks for the first-run agreement (copyright_notice.require_agreement) before the window opens; the per-export copyright prompts are gone.
2026-12-03  Recent files (v2.1.1-10): load() records every opened file in recent_files.py; the Open picker offers MIDI, MusicXML and project files from it.
2026-12-03  Fast engrave (v2.1.1-09): the "Fast engrave (experimental)" check box in the advanced options sends the score to Verovio through fast_xml.py instead of music21 (about 25x faster to write).
2026-12-03  Free note moves (v2.1.1-08): drag_plan() also drops a head onto empty space - the target beat is read from the x position between the engraved heads of that system (snapped to a quarter beat), so a note can go to any beat, in any later bar, without landing on another note.
2026-12-03  Instant score feedback (v2.1.1-07): notes added since the last engraved page are drawn at once as pending note heads (ghost_points / shown_ids), until the background engrave replaces them.
2026-12-03  Keyboard latency (v2.1.1-06): the pause before engraving is 400 ms (setting key_engrave_ms, 150-3000) instead of 700.
2026-12-03  Keyboard latency (v2.1.1-05): while a keyboard edit mode is on, changed() waits 700 ms of quiet before engraving (once per burst of keys) and
            autosaves after 8 s; engrave_chip() / refresh_key_bars() tell the key bars whether the score is updating.
2026-11-29  Key tips (v2.0.9-104): key_tips() / key_tip_badges() for the key-tips card.
2026-11-29  Score keyboard mode (v2.0.9-102): Stave owns a ScoreKeys (score_keys.py), Ctrl+K toggles it.
2026-11-29  Keyboard editing (v2.0.9-101): Stave owns a KeyEditor (key_editor.py); add_note_at takes an optional length in beats.
2026-11-29  Fix (v2.0.9-100): note hits were matched to notes using a fixed 120 bpm, so on a file with another tempo clicks missed later notes (worse towards the right) and selected the stave instead; collect_hits now gets the engraved tempo.
2026-11-29  Stave split / pedal ranges are note spin boxes showing "60 (C4)" and accepting numbers or note names (pitch_spin.py, v2.0.9-96).
2026-11-29  refresh_roll also builds the shadows while the roll shows only the quantised notes (v2.0.9-94).
2026-11-29  params()["adv"]["solfa_doh"]: the doh chosen in the Sol-fa entry reaches the engraver (v2.0.9-93).
2026-11-29  open_solfa_entry(): the Sol-fa entry grid (solfa_entry.py) - type S A T B in tonic sol-fa under the notes already in the score, hear them as you type, apply them as notes (v2.0.9-91).
2026-11-28  Custom stave layouts (v2.0.9-88): the Layout list also holds your own layouts (layouts.py, edited in layout_editor.py via "Edit custom layouts..."); kind() names the chosen one, organ_params() carries its data to the engraver, the .ss stores it.
2026-11-28  Unsaved changes: any edit (notes, tracks, channels, settings) sets `unsaved`; opening a file, Save project / Save project as, or Save edited MIDI clears it. confirm_discard() asks Save project / Export MIDI / Discard / Cancel before the app (or the standalone window) closes.
2026-11-28  Duplicate shortcut is Ctrl+B (hints updated).
2026-11-28  Play state: while a take or preview plays (and is not paused) edits are held, not applied. changed() (quantise / engrave / autosave) and refresh_roll() are deferred and run once when playback stops or pauses, so the playhead is not starved; the MIDI transport tool bar gets an objectName.
2026-11-28  ensure_roll(): creates the roll window without docking or showing it (show_roll uses it), so the main window can build it in the background.
2026-11-28  prewarm_engraver(): starts the engraving process and its warm-up job in the background (called by the main window at start-up) so the first engrave is not slowed by the process start and the imports.
2026-11-28  Changelog labels of the module split now use the v2.0.9 patch numbers (comments only, no code change).
2026-11-28  refresh_roll passes each quantised note's track and channel with its shadow so the roll can fade the shadows of inactive tracks.
2026-11-27  Modularisation (v2.0.9-69): BarLine, ScorePage, NoteItem, PianoKeys, VelocityLane, RollView (+ ROW), SolfaDialog, LyricsDialog, StopPicker, _Ticked, VoiceRegDialog, SetterPicker moved verbatim to score_widgets.py / roll_widgets.py / stave_dialogs.py and re-imported here (roll_window.py still reads them as midi_stave.<Name>); Stave stays.
2026-11-25  The roll view takes its drawing options (smoothing, GPU viewport) from gui_metrics (Appearance > Studio > Performance & GPU).
2026-11-24  Default stave layout from the notes (auto_layout): solo / grand / organ + pedal / choir / one stave per channel or track.
2026-11-25  Playhead: when the recorded take itself plays (Play from the shared transport), file time is the roll time. It was read as if bar 1 were time 0,
            so the playhead ran one lead-in (about a bar) ahead of the audio.
2026-11-25  Open MIDI uses the shared picker (open_midi.py); the takes folder follows the bridge's MIDI folder (recordings show up here).
2026-11-25  A loaded file asks the roll to fit and centre its notes.
2026-11-23  A loaded file scrolls to bar 1 (no empty lead-in between the keys and the first bar).
2026-11-20  Setter file names saved before the names repair (markers, projects) are mapped to the renamed files (sessionmeta.canonical_filename).
2026-11-19  write_organ_file(path): the file the organ plays (notes on the manual channels, setter and registration markers), for the GrandOrgue-native export.
2026-11-17  The score follows the music again after Pause / Play from any window (a still playhead re-arms the follow; a redraw while paused no longer restarts playback).
2026-11-16  Shared transport pause hooks into the bridge player, preserving the edited-score resume position; Stop and loading another score clear that position.
2026-11-13  Piano roll snapping like FL Studio: the note end / start, the whole note and a new note follow the snap LIVE while dragging (not only on release);
            hold Alt = free. add_note_at(free=...). Snap stays on by default.
2026-11-12  roll_host hook: inside the main app the piano roll is shown as a dock of the main window (show_roll calls it); standalone it is still its own window.
2026-11-12  Shared MIDI transport tool bar (Play / Stop / Loop / Metronome / Save / position) on top when the editor runs inside the main app (install_transport); same bar in the piano roll.
2026-11-12  One MIDI everywhere: loaded_hook(path) tells the main window which MIDI / project media this editor just opened, so the main
            window (and the piano roll, which is part of this editor) stay on the same file; the main window does the same the other way.
2026-11-12  Project file (.ss, see project.py): every setting, the bar lines and per-bar grids, track / manual mapping, setters,
            division labels, pedal marks, words and (only if edited) the piano-roll notes are saved next to the MIDI as you work
            (autosave 1.5 s after a change, and on close) and come back when the MIDI or the .ss is opened. The MIDI is linked
            (relative path, absolute path, size, SHA-1), never copied or changed. Open project... / Save project as... in the
            Recording box; a changed MIDI asks whether to keep the settings. Words now live in the .ss (old .lyrics.json is
            still read). Double-click a .ss: `python midi_stave/stave_station.py file.ss`.
2026-11-10  Score follow: keeps the playing bar in view while it stays on one bar, a new bar always follows, and Play after Stop follows
            from the first bar; scrolling by hand pauses the follow for 3 s.
2026-10-24  Words: "Words (lyrics)..." - up to six verses under the staves, for all voices or one voice (hyphens split
            syllables, _ = note without a new syllable); kept next to the file as <file>.lyrics.json.
2026-10-24  Timeline is a seek bar: click or drag to move to a position (plays from there); "Bar N" box goes to a bar.
2026-10-24  Look: Material Design icons (qtawesome, optional - painted icons are the fallback), tool strip and transport
            bar can be dragged to any edge or torn off as floating palettes (layout remembered; View > Reset window
            layout), Properties panel folds to a slim strip (button or F4) and can be detached; polished style sheet.
2026-10-24  Tonic sol-fa (solfa.py): choose the voices (SATB alone, or with the organ staves), the key (doh; minor keys
            lah-based) and bars per line; preview, Save PDF or Print. Export section button "Tonic sol-fa...".
2026-10-24  "Advanced organ notation" section: multi-measure rests (only where every stave is silent; the pedal alone
            gets "Ped. tacet"), clef switch on the manual staves, "Organ (for rehearsal only)" label, registrations
            printed as Gt.: Principal 8', 4', 2' | Sw.: ... with the feet in descending order.
2026-10-24  New layout (chrome.py): slim icon tool strip on the left (open, save, PDF, undo / redo, tools Select / Add /
            Erase / Toe / Heel with keys V A E T H, step, play, stop) and a Properties panel on the right showing the
            selected note(s) - pitch, start, length, velocity, pedal mark, manuals - above folding sections that
            hold all the other options. Piano roll and score get the whole middle.
2026-10-24  Score is edited by hand: grab a note head and drag it up / down (snaps to the key's scale steps, an orange
            ghost shows where it lands and its name, the new pitch sounds on the organ as you pass it) or sideways (snaps
            to the neighbouring note positions); release to apply to the whole selection. Pedal marks: drag Toe (^) /
            Heel (U) from the top palette onto a note head (or right-click > Pedal mark). Engraving follows organ
            practice: brace over Manual I/II + bracket over all staves, Manual I / Manual II / Pedal names (Man. / Ped.
            on later systems), "Ped. tacet" over 4+ bars of pedal rest.
2026-10-24  Red playing-bar fixed (a self-closing SVG group threw the bar search off, so some bars never lit up). Fixed
            transport bar on top (Play / Stop / Play selection, timeline, loaded file); Space = play / stop. Loading a
            file while playing stops it and shows the top of the new score. Voices are given manuals from what the file
            says they are (track name, GM instrument, register); the voice row tooltip lists suggested stops.
2026-10-23  Engraving runs in a separate process (engrave_job.py): the heavy music21 / Verovio work no longer freezes the
            console or starves its MIDI threads. The engraved score is interactive: click a note head to select it
            (Shift = add), drag a box to select many, right-click for the note menu, arrow keys / Del edit it. Step
            sequence: select notes, then Step > / < Step (or KeyLab >> / << in Step mode) plays them chord by chord on
            the organ; "Play selection" plays the selection in time.
MIDI -> Stave: turn a recording (or any MIDI file) into sheet music you can tune before printing.

Top: the performance as a piano roll with draggable bar lines. Where you played slow, rushed or lagged, drag the bar
line to where the bar really starts; every note inside the bar re-fits. Orange outlines show where each note will land
after quantising. Bottom: the engraved score, redrawn a moment after every change. Export PDF / MusicXML / straightened MIDI.

CHANGELOG
2026-10-20  Added: transpose (semitones, or "Move piece to key" from the detected key, e.g. Eb -> C), editable stave
            names (Organ, Trombone, ...), 1/64 notes, final double bar, slurs on joined-up phrases and optional
            staccato dots (taken from how legato you actually played), and MusicXML / .mxl files can be opened
            (their written bars, tempo and parts are used as they are, one stave per part).
2026-10-20  First version. Piano roll with draggable bar lines (right-click: insert / delete a bar line), per-bar length
            and grid, nudge buttons, ghost outlines of the quantised notes, automatic bar / tempo / triplet detection
            that follows rubato, layouts (solo, grand staff, organ, choir SATB, per channel), key, dynamics from
            velocity, live preview (Verovio) and PDF / MusicXML / straightened-MIDI export. Takes recorded by the
            console (Scripts\\midi) are listed on the left: double-click one to load it.
"""

import json
import os
import time
import sys
import threading
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if os.path.dirname(HERE) not in sys.path:
    sys.path.insert(1, os.path.dirname(HERE))

from PySide6.QtCore import QByteArray, QPointF, QRect, QRectF, QSettings, QSize, Qt, QTimer, Signal
from PySide6.QtGui import QBrush, QColor, QKeySequence, QPageSize, QPainter, QPdfWriter, QPen, QShortcut
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtSvgWidgets import QSvgWidget
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QDialog, QDialogButtonBox, QListWidgetItem, QComboBox, QDoubleSpinBox, QFileDialog, QFormLayout, QFrame, QGridLayout, QGraphicsRectItem, QGraphicsScene,
    QGraphicsView, QGroupBox, QHBoxLayout, QLabel, QLineEdit, QListWidget, QMainWindow, QMenu, QMessageBox,
    QPushButton, QScrollArea, QSlider, QSpinBox, QSplitter, QVBoxLayout, QWidget,
)
from keylab_bridge.tempo import TempoSession
from tempo_control import TempoControl

import core
import key_editor
import score_keys
import render
import project
import sessionmeta
import chrome
import polish
import layouts
from pitch_spin import NoteSpinBox
import solfa
from score_widgets import BarLine, ScorePage
from roll_widgets import ROW, NoteItem, PianoKeys, RollView, VelocityLane
from stave_dialogs import LyricsDialog, SetterPicker, SolfaDialog, StopPicker, VoiceRegDialog, _Ticked

SHEET_FOLDER = r"C:\Audio\sheet music"
PAGE_SIZES = {"A4": (2100, 2970, QPageSize.PageSizeId.A4), "Letter": (2159, 2794, QPageSize.PageSizeId.Letter)}
KEYS = ["auto"] + ["C", "G", "D", "A", "E", "B", "F#", "F", "Bb", "Eb", "Ab", "Db", "Gb",
                   "a", "e", "b", "f#", "c#", "d", "g", "c", "f", "bb", "eb"]
def tonic_pc(name):
    """'Eb' -> 3, 'f#' -> 6, 'bb' (B-flat minor) -> 10."""
    value = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}[name[0].upper()]
    for ch in name[1:]:
        value += 1 if ch == "#" else -1 if ch == "b" else 0
    return value % 12


TIME_SIGS = {"4/4": 4.0, "3/4": 3.0, "2/4": 2.0, "6/8": 3.0, "5/4": 5.0, "12/8": 6.0, "2/2": 4.0, "3/8": 1.5}
























KINDS = ['solo', 'grand', 'organ', 'choir', 'channels', 'voices', 'organbass', 'organx']




class Stave(QMainWindow):
    result_ready = Signal(int, object)
    hwStep = Signal(int)
    tempoChanged = Signal(int)
    unsaved = False                # edits since the file was opened or last saved / exported (the .ss autosave does not clear it)
    _held_change = None            # edits made during playback, applied when it stops (see playing())
    _held_roll = False
    _was_playing = False

    def __init__(self):
        super().__init__()
        self.setWindowTitle("MIDI to Stave")
        self.notes, self.info, self.path = [], {}, None
        self.barmap = core.BarMap([0.0, 2.0])
        self.bar_grid = {}
        self.selected_bar = None
        self.qnotes = []
        self.pages = []
        self.xml = ""
        self.generation = 0
        self.lock = threading.Lock()
        self.settings = QSettings("KeyLabGrandOrgue", "MidiStave")
        self.tempo_controller = TempoSession()
        self.tempo_controller.add_listener(self._tempo_session_changed)
        self.tempoChanged.connect(self._tempo_changed)
        self.result_ready.connect(self._on_result)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.rebuild)
        self.loaded_hook = None                                    # set by the main window: loaded_hook(path) after a file is opened here
        self.project_path, self.notes_edited = None, False         # the .ss this MIDI belongs to; piano-roll notes differ from the MIDI
        self._restoring, self._project_failed = False, False
        self.project_timer = QTimer(self)
        self.project_timer.setSingleShot(True)
        self.project_timer.timeout.connect(self.save_project)
        self._build_ui()
        geometry = self.settings.value("geometry")
        if geometry:
            self.restoreGeometry(geometry)
        else:
            self.resize(1500, 950)
        state = self.settings.value("splitters")
        if state:
            self.splitter.restoreState(state)
            self.body.restoreState(self.settings.value("body", self.body.saveState()))
        QTimer.singleShot(0, self.prewarm_engraver)          # start the engraving process while the window is being shown

    def set_tempo_controller(self, controller):
        if self.tempo_controller is not controller:
            self.tempo_controller.remove_listener(self._tempo_session_changed)
            self.tempo_controller = controller
            self.tempo_controller.add_listener(self._tempo_session_changed)
            self.tempo_control.set_controller(controller)
            self.changed(delay=0)

    def _tempo_session_changed(self, bpm, _origin):
        self.tempoChanged.emit(bpm)

    def _tempo_changed(self, _bpm):
        self.changed(delay=0)

    # ---- ui
    def _build_ui(self):
        self.body = QSplitter(Qt.Orientation.Horizontal)
        self.setCentralWidget(self.body)
        side = QScrollArea()
        side.setWidgetResizable(True)
        side.setMinimumWidth(455)
        side.setMaximumWidth(600)
        side.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        panel = QWidget()
        column = QVBoxLayout(panel)
        side.setWidget(panel)
        self.body.addWidget(side)

        files = QGroupBox("Recording")
        f = QVBoxLayout(files)
        row = QHBoxLayout()
        open_btn = QPushButton("Open MIDI...")
        open_btn.clicked.connect(self.open_dialog)
        takes_btn = QPushButton("Takes folder...")
        takes_btn.clicked.connect(self.choose_takes)
        row.addWidget(open_btn)
        row.addWidget(takes_btn)
        f.addLayout(row)
        prow = QHBoxLayout()
        open_proj = QPushButton("Open project...")
        open_proj.setToolTip("A .ss project: the linked MIDI plus every setting, bar line and mapping exactly as you left them")
        open_proj.clicked.connect(self.open_project_dialog)
        save_proj = QPushButton("Save project as...")
        save_proj.setToolTip("The project saves itself next to the MIDI as you work. Use this to keep it somewhere else "
                             "(the link to the MIDI is stored relative to the project file, so the folder can be moved).")
        save_proj.clicked.connect(self.save_project_as)
        prow.addWidget(open_proj)
        prow.addWidget(save_proj)
        f.addLayout(prow)
        self.takes_list = QListWidget()
        self.takes_list.setMaximumHeight(130)
        self.takes_list.itemDoubleClicked.connect(lambda item: self.load(item.data(Qt.ItemDataRole.UserRole)))
        f.addWidget(self.takes_list)
        column.addWidget(files)

        bars = QGroupBox("Bars (drag the orange/teal lines on the roll)")
        b = QFormLayout(bars)
        self.meter = QComboBox()
        self.meter.addItems(list(TIME_SIGS))
        self.tempo_control = TempoControl(self.tempo_controller)
        self.bpm = self.tempo_control
        self.follow = QSlider(Qt.Orientation.Horizontal)
        self.follow.setRange(0, 100)
        self.follow.setValue(60)
        detect = QPushButton("Detect bars")
        detect.clicked.connect(self.detect_bars)
        shift_row = QHBoxLayout()
        for text, step in (("<< bar 1 earlier", -1), ("later >>", 1)):
            btn = QPushButton(text)
            btn.clicked.connect(lambda _=False, s=step: self.shift_downbeat(s))
            shift_row.addWidget(btn)
        b.addRow("Time signature", self.meter)
        b.addRow(self.bpm)
        b.addRow("Follow my timing", self.follow)
        b.addRow(detect)
        b.addRow("Start on another beat", shift_row)
        self.sel_label = QLabel("No bar selected - click a bar line")
        self.bar_beats = QDoubleSpinBox()
        self.bar_beats.setRange(0.5, 16)
        self.bar_beats.setSingleStep(0.5)
        self.bar_beats.setValue(4)
        self.bar_beats.valueChanged.connect(self.bar_beats_changed)
        self.bar_grid_box = QComboBox()
        self.bar_grid_box.addItems(["as global", "1/8", "1/16", "1/32", "1/64", "triplets"])
        self.bar_grid_box.currentIndexChanged.connect(self.bar_grid_changed)
        nudge = QHBoxLayout()
        for text, delta in (("-20 ms", -0.02), ("-5 ms", -0.005), ("+5 ms", 0.005), ("+20 ms", 0.02)):
            btn = QPushButton(text)
            btn.clicked.connect(lambda _=False, d=delta: self.nudge_selected(d))
            nudge.addWidget(btn)
        b.addRow(self.sel_label)
        b.addRow("Selected bar: beats", self.bar_beats)
        b.addRow("Selected bar: grid", self.bar_grid_box)
        b.addRow("Nudge its start", nudge)
        column.addWidget(bars)

        quant = QGroupBox("Quantise")
        q = QFormLayout(quant)
        self.grid = QComboBox()
        self.grid.addItems(list(core.GRID_CHOICES))
        self.grid.setCurrentText("1/16")
        self.triplets = QCheckBox("Find triplets automatically")
        self.triplets.setChecked(True)
        self.legato = QDoubleSpinBox()
        self.legato.setRange(0, 2)
        self.legato.setSingleStep(0.25)
        self.legato.setValue(0.5)
        self.chord = QSpinBox()
        self.chord.setRange(0, 150)
        self.chord.setValue(45)
        self.chord.setSuffix(" ms")
        self.source = QComboBox()
        self.source.addItems(["Quantised (clean score)", "Raw (notes as played)"])
        self.source.setToolTip("What the stave is built from. Quantised = snapped to the grid for a readable score.\n"
                               "Raw = the played timing kept as closely as notation allows (32nd-note grid, no gap closing): "
                               "shows legato and rubato, but is harder to read. The MIDI itself is never changed by this choice.")
        self.source.currentIndexChanged.connect(lambda *_: self.changed())
        self.shape_btn = QPushButton("Shape MIDI timing...")
        self.shape_btn.setToolTip("Time-based or grid quantise with strength, swing, humanise, legato / slur and a MIDI-note range")
        self.shape_btn.clicked.connect(self.open_shape)
        q.addRow("Stave shows", self.source)
        q.addRow("Smallest note", self.grid)
        q.addRow(self.triplets)
        q.addRow("Close gaps up to (beats)", self.legato)
        q.addRow("Chord window", self.chord)
        q.addRow(self.shape_btn)
        column.addWidget(quant)

        lay = QGroupBox("Staves")
        l = QFormLayout(lay)
        self.layout_kind = QComboBox()
        self.layout_kind.addItems(["Solo (one stave)", "Grand staff (piano)", "Organ (2 manuals + pedal)",
                                   "Choir SATB", "One stave per channel",
                                   "Orchestral: one stave per MIDI track / channel",
                                   "Organ (2 manuals + bass-note pedal)", "Organ (choose manuals + pedal)"])
        self.custom_layouts = layouts.load(self.settings)
        self._last_layout = 0
        self.split = NoteSpinBox()
        self.split.setRange(24, 100)
        self.split.setValue(60)
        self.split2 = NoteSpinBox()
        self.split2.setRange(24, 100)
        self.split2.setValue(53)
        self.split3 = NoteSpinBox()
        self.split3.setRange(24, 100)
        self.split3.setValue(67)
        self.pedal = NoteSpinBox()
        self.pedal.setRange(24, 80)
        self.pedal.setValue(48)
        self.stave_names = QLineEdit()
        # organ options (layouts "Organ (2 manuals + bass-note pedal)" and "Organ (choose manuals + pedal)")
        self.organ_manuals = QSpinBox()
        self.organ_manuals.setRange(1, 5)
        self.organ_manuals.setValue(2)
        self.organ_names_set = QComboBox()
        self.organ_names_set.addItems(list(core.NAME_SETS) + ["Custom"])
        self.organ_names = QLineEdit()
        self.organ_names.setToolTip("Manual names, highest stave first, comma separated. These are display names: the first manual "
                                    "always maps to the same GrandOrgue manual however you name it.")
        self.organ_pedal = QComboBox()
        self.organ_pedal.addItems(["Pedal by range", "Pedal from the bass notes", "No pedal"])
        self.organ_pedal.setToolTip("Range: everything below the Pedal limit. Bass notes: the lowest note of every chord (at or below the limit) as a mono bass line.")
        self.organ_box = QWidget()
        og = QFormLayout(self.organ_box)
        og.setContentsMargins(0, 0, 0, 0)
        og.addRow("Manuals", self.organ_manuals)
        og.addRow("Names", self.organ_names_set)
        og.addRow("  ", self.organ_names)
        og.addRow("Pedal", self.organ_pedal)
        choice = self.organ_names_set.currentText()                 # first fill without rebuilding the rows (they do not exist yet)
        self.organ_names.setText(", ".join(core.NAME_SETS[choice][0]))
        self.organ_names.setEnabled(False)
        self.organ_names_set.currentIndexChanged.connect(self._organ_names_preset)
        for w in (self.organ_manuals, self.organ_pedal):
            (w.valueChanged if isinstance(w, QSpinBox) else w.currentIndexChanged).connect(self._organ_changed)
        self.organ_names.editingFinished.connect(self._organ_changed)
        l.addRow("Layout", self.layout_kind)
        l.addRow(self.organ_box)
        l.addRow("Stave names (comma separated)", self.stave_names)
        self.manuals = sessionmeta.manual_channels()
        self.manual_channel = {n: ch for n, _p, ch in self.manuals}
        self.manual_box = QGroupBox("Each stave plays on (GrandOrgue manuals)")
        outer = QVBoxLayout(self.manual_box)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setMinimumHeight(110)
        scroll.setMaximumHeight(260)
        holder = QWidget()
        self.manual_rows = QVBoxLayout(holder)
        scroll.setWidget(holder)
        outer.addWidget(scroll)
        outer.addWidget(QLabel("Tick the manuals a voice plays (many voices can share one). "
                               "'Reg' gives the voice its own stop registration from an existing setter."))
        self.manual_checks = []                      # per stave: {manual name: QCheckBox}
        self.track_map = {}                          # (track, channel) -> {"manuals": [names], "reg": [registration changes]}: the Tracks list's organ mapping
        self.voice_reg = []                          # per stave: [{"bar", "kind": "setter"|"stops", ...}] registration changes
        self.seek_hook = None
        self.lyrics = {}
        self.raw_playing_hook = None                  # set by the bridge: True while the loaded take file (not _preview.mid) is playing
        self.play_hook = self.stop_hook = self.pause_hook = self.pos_hook = self.paused_hook = None   # set by the bridge: play / stop / pause / position
        self.sel_notes, self.undo_stack, self.redo_stack = set(), [], []
        self.hl_bar, self.page_widgets = None, []
        self.pool, self.job_running, self.job_dirty = None, False, False
        self.hits, self.page_dims, self.hit_params, self.spaces = [], [], {}, []
        self.signs = {}                              # pedal marks: (track, channel, pitch, start s) -> 'toe' | 'heel'
        self.chord_hook = None                       # set by the bridge: sound notes on the organ at once
        self.gate_hook = None                        # set by the bridge: gate_hook(on, [(channel, note, velocity)]) holds / releases notes
        self.audition_mode, self._aud_items, self._scrub_on = False, [], set()
        self.step_groups, self.step_index, self.step_ids, self.step_until = [], 0, frozenset(), 0.0
        self.play_timer = QTimer(self)
        self.play_timer.timeout.connect(self.poll_playhead)
        self.play_timer.start(50)
        l.addRow(self.manual_box)
        l.addRow("Split note (60 = middle C)", self.split)
        l.addRow("Choir: tenor / soprano split", self.split2)
        l.addRow("Choir: alto / soprano split", self.split3)
        l.addRow("Organ: pedal below", self.pedal)
        self.hold = QDoubleSpinBox()
        self.hold.setRange(0, 8)
        self.hold.setSingleStep(0.5)
        self.hold.setToolTip("A line that dips just below / above a split point stays on its stave when the next note follows "
                             "within this many beats (0 = strict split). Use right-click > Show on stave for single notes.")
        self.hold.valueChanged.connect(self.changed)
        l.addRow("Keep a line on its stave (beats)", self.hold)
        column.addWidget(lay)

        tg = QGroupBox("MIDI tracks in this file")
        tl = QVBoxLayout(tg)
        self.track_list = QListWidget()
        self.track_list.setMaximumHeight(170)
        self.track_list.setToolTip("Every track with the name stored in the file, its MIDI channel, instrument (General MIDI "
                                   "program), note count and range. (empty) = the track carries no notes.")
        tl.addWidget(QLabel("Tick the tracks that are shown on the stave (one instrument or choir voice per sheet)."))
        tl.addWidget(self.track_list)
        row = QHBoxLayout()
        for text, state in (("Show all", True), ("Show none", False)):
            b = QPushButton(text)
            b.clicked.connect(lambda _=False, st=state: self.set_all_tracks(st))
            row.addWidget(b)
        only = QPushButton("Only highlighted")
        only.clicked.connect(self.only_current_track)
        row.addWidget(only)
        tl.addLayout(row)
        self.track_list.itemChanged.connect(self._track_toggled)
        column.addWidget(tg)

        self.sel_stave = None
        self.stave_bands = []
        self.hidden_tracks = set()           # (track, channel) pairs left off the stave
        self.setters = []                    # [{"bar": 0-based, "filename", "id", "name"}]
        self.combos = sessionmeta.load_combos()
        sg = QGroupBox("Organ setters (stop combinations by bar)")
        sl = QVBoxLayout(sg)
        self.setter_list = QListWidget()
        self.setter_list.setMaximumHeight(130)
        sl.addWidget(self.setter_list)
        row = QHBoxLayout()
        for text, handler in (("Add at selected bar...", self.add_setter), ("Remove", self.remove_setter)):
            btn = QPushButton(text)
            btn.clicked.connect(handler)
            row.addWidget(btn)
        sl.addLayout(row)
        self.setter_hint = QLabel("" if self.combos else "No setter list found (config.yaml / Combinations folder).")
        sl.addWidget(self.setter_hint)
        column.addWidget(sg)

        nota = QGroupBox("Notation")
        n = QFormLayout(nota)
        self.key = QComboBox()
        self.key.addItems(KEYS)
        self.dynamics = QCheckBox("Dynamics from how hard I played (pp, mf, ...)")
        self.dynamics.setChecked(True)
        self.dyn_bias = QSpinBox()
        self.dyn_bias.setRange(-3, 3)
        self.title = QLineEdit()
        self.composer = QLineEdit()
        self.arranger = QLineEdit()
        self.arranger.textChanged.connect(lambda *_: self.changed(delay=700))
        self.page = QComboBox()
        self.page.addItems(list(PAGE_SIZES))
        self.scale = QSpinBox()
        self.scale.setRange(20, 80)
        self.scale.setValue(40)
        self.scale.setSuffix(" %")
        self.transpose = QSpinBox()
        self.transpose.setRange(-12, 12)
        self.transpose.setSuffix(" semitones")
        self.to_key = QComboBox()
        self.to_key.addItem("-")
        self.to_key.addItems(KEYS[1:])
        self.src_key_label = QLabel("Detected key: -")
        self.slurs = QCheckBox("Slur joined-up (legato) phrases")
        self.slurs.setChecked(True)
        self.staccato = QCheckBox("Staccato dots on short, detached notes")
        self.final_bar = QCheckBox("Final double bar at the end")
        self.final_bar.setChecked(True)
        n.addRow("Key signature", self.key)
        n.addRow(self.src_key_label)
        n.addRow("Move piece to key", self.to_key)
        n.addRow("Transpose by", self.transpose)
        n.addRow(self.slurs)
        n.addRow(self.staccato)
        n.addRow(self.final_bar)
        n.addRow(self.dynamics)
        n.addRow("Dynamics louder/softer", self.dyn_bias)
        n.addRow("Title", self.title)
        n.addRow("Composer", self.composer)
        n.addRow("Arranger", self.arranger)
        self.sp_staff, self.sp_group, self.sp_system = QSpinBox(), QSpinBox(), QSpinBox()
        self.sp_staff.setRange(4, 30); self.sp_staff.setValue(12)
        self.sp_group.setRange(4, 30); self.sp_group.setValue(12)
        self.sp_system.setRange(2, 20); self.sp_system.setValue(4)
        self.sp_note = QDoubleSpinBox()
        self.sp_note.setRange(0.1, 1.0); self.sp_note.setSingleStep(0.05); self.sp_note.setValue(0.25)
        for w, label, tip in ((self.sp_staff, "Gap between staves", "Staff spaces between unrelated staves (manuals to pedal: raise to ~14 for room for ledger lines and footings)"),
                              (self.sp_group, "Gap inside a brace / bracket", "Staff spaces between the two manuals (or the choir staves)"),
                              (self.sp_system, "Gap between systems", "Staff spaces between one system and the next"),
                              (self.sp_note, "Note spacing", "Horizontal spacing: bigger = airier bars")):
            w.setToolTip(tip)
            w.valueChanged.connect(lambda *_: self.changed(delay=500))
            n.addRow(label, w)
        n.addRow("Page", self.page)
        n.addRow("Notation size", self.scale)
        column.addWidget(nota)

        adv = QGroupBox("Advanced organ notation")
        al = QVBoxLayout(adv)
        self.adv_multirest = QCheckBox("Multi-measure rests (a bar-count rest where every stave is silent)")
        self.adv_multirest_n = QSpinBox()
        self.adv_multirest_n.setRange(2, 32)
        self.adv_multirest_n.setValue(4)
        self.adv_multirest_n.setPrefix("from ")
        self.adv_multirest_n.setSuffix(" bars")
        self.adv_clef = QCheckBox("Clef switch on the manual staves (bass clef when the hand plays low)")
        self.adv_rehearsal = QCheckBox('Label the organ "Organ (for rehearsal only)"')
        self.adv_registration = QCheckBox("Print registrations as Gt.: Principal 8', 4', 2' | Sw.: ... (feet in descending order)")
        self.adv_voices = QCheckBox("Separate held notes from moving notes into two voices (stems up / down)")
        self.adv_voices.setChecked(True)
        self.adv_nvoices = QSpinBox()
        self.adv_nvoices.setRange(1, 4)
        self.adv_nvoices.setValue(2)
        self.adv_nvoices.setPrefix("up to ")
        self.adv_nvoices.setSuffix(" voices per stave")
        self.adv_nvoices.valueChanged.connect(self.changed)
        self.adv_tidy = QCheckBox("Tidy rests: beat-aligned, one whole-bar rest, hidden in the second voice")
        self.adv_tidy.setChecked(True)
        self.adv_fast = QCheckBox("Fast engrave (experimental): notes, chords, rests, ties only - no dynamics, slurs, lyrics, braces or second voices")
        for w in (self.adv_voices, self.adv_tidy):
            w.toggled.connect(self.changed)
        al.addWidget(self.adv_nvoices)
        for w in (self.adv_voices, self.adv_tidy, self.adv_multirest, self.adv_clef, self.adv_rehearsal, self.adv_registration, self.adv_fast):
            al.addWidget(w)
            w.toggled.connect(self.changed)
        self.divisions = {}                                  # bar index -> label printed above the first stave
        dv = QHBoxLayout()
        self.div_box = QComboBox()
        self.div_box.setEditable(True)
        self.div_box.addItems(["Great", "Swell", "Choir", "Positiv", "Pedal", "Man. I", "Man. II", "r.h.", "l.h.",
                               "II/I", "III/I", "I/P", "II/P", "Gt. to Ped."])
        add = QPushButton("Label at selected bar")
        add.clicked.connect(self.add_division)
        clear = QPushButton("Clear")
        clear.clicked.connect(self.clear_division)
        dv.addWidget(self.div_box, 1)
        dv.addWidget(add)
        dv.addWidget(clear)
        al.addLayout(dv)
        self.div_list = QLabel("Division / coupler labels: none")
        al.addWidget(self.div_list)
        row_ = QHBoxLayout()
        row_.addSpacing(24)
        row_.addWidget(self.adv_multirest_n)
        row_.addStretch(1)
        al.addLayout(row_)
        self.adv_multirest_n.valueChanged.connect(self.changed)
        column.addWidget(adv)

        ed = QGroupBox("Note editor (piano roll)")
        el = QFormLayout(ed)
        self.snap = QCheckBox("Snap to the grid above")
        self.snap.setChecked(True)
        self.new_len = QComboBox()
        self.new_len.addItems([t for t, _b in self.LENGTHS])
        self.new_len.setCurrentText("Quarter note (crotchet)")
        el.addRow(self.snap)
        el.addRow("New note length", self.new_len)
        self.play_quantised = QCheckBox("Play what the stave shows (quantised, transposed)")
        self.play_quantised.setChecked(True)
        el.addRow(self.play_quantised)
        el.addRow(QLabel("Click a note to select (Shift = several), drag to move in time / pitch.\n"
                         "Up / Down = pitch (Shift = octave), Left / Right = nudge (Ctrl = 10 ms),\n"
                         "Del = delete, Ctrl+B = duplicate, double-click empty space = add a note,\n"
                         "right-click a note = length / velocity / delete, Ctrl+Z / Ctrl+Y = undo / redo."))
        self.step_mode = QCheckBox("Step mode: KeyLab >> / << (or Enter) plays the next / previous chord of the selection")
        el.addRow(self.step_mode)
        sbtns = QHBoxLayout()
        for text, handler in (("< Step", lambda: self.step_play(-1)), ("Step >", lambda: self.step_play(1)),
                              ("Play selection", lambda: self.play_on_organ(True))):
            btn = QPushButton(text)
            btn.clicked.connect(lambda _=False, h=handler: h())
            sbtns.addWidget(btn)
        el.addRow(sbtns)
        self.hwStep.connect(self.step_play)
        QShortcut(QKeySequence("Return"), self, lambda: self.step_play(1))
        ebtns = QHBoxLayout()
        for text, handler in (("Undo", self.undo), ("Redo", self.redo), ("Save edited MIDI...", self.save_edited_midi)):
            btn = QPushButton(text)
            btn.clicked.connect(handler)
            ebtns.addWidget(btn)
        el.addRow(ebtns)
        QShortcut(QKeySequence("Ctrl+Z"), self, self.undo)
        QShortcut(QKeySequence("Ctrl+Y"), self, self.redo)
        QShortcut(QKeySequence("Ctrl+N"), self, self.new_blank)
        QShortcut(QKeySequence("F2"), self, self.show_roll)
        column.addWidget(ed)

        out = QGroupBox("Export")
        o = QVBoxLayout(out)
        hear = QHBoxLayout()
        for text, handler in (("Play on organ", self.play_on_organ), ("Stop", self.stop_on_organ)):
            btn = QPushButton(text)
            btn.clicked.connect(handler)
            hear.addWidget(btn)
        o.addLayout(hear)
        for text, handler in (("Words (lyrics)...", self.open_lyrics), ("Tonic sol-fa...", self.open_solfa), ("Sol-fa entry...", self.open_solfa_entry), ("Export PDF...", self.export_pdf), ("Export MusicXML...", self.export_xml),
                              ("Export straightened MIDI...", self.export_midi)):
            btn = QPushButton(text)
            btn.clicked.connect(handler)
            o.addWidget(btn)
        column.addWidget(out)
        column.addStretch(1)

        for widget in (self.grid, self.layout_kind, self.key, self.page):
            widget.currentIndexChanged.connect(self.changed)
        for widget in (self.triplets, self.dynamics, self.slurs, self.staccato, self.final_bar):
            widget.toggled.connect(self.changed)
        self.transpose.valueChanged.connect(self.transpose_edited)
        self.to_key.currentIndexChanged.connect(self.apply_target_key)
        self.layout_kind.currentIndexChanged.connect(self.update_name_hint)
        self._fill_layout_combo()
        self.layout_kind.activated.connect(self._layout_activated)
        self.stave_names.textChanged.connect(lambda *_: self.changed(delay=700))

        self.src_key = None
        self.need_probe = True
        for widget in (self.legato, self.chord, self.split, self.split2, self.split3, self.pedal, self.dyn_bias, self.scale):
            widget.valueChanged.connect(self.changed)
        for widget in (self.title, self.composer):
            widget.textChanged.connect(lambda *_: self.changed(delay=700))
        self.meter.currentIndexChanged.connect(self.detect_bars)

        self.splitter = QSplitter(Qt.Orientation.Vertical)
        self.body.addWidget(self.splitter)
        self.roll = RollView()
        self.roll.window_ref = self
        self.key_editor = key_editor.KeyEditor(self)      # edit cursor + keys for the piano roll (key_editor.py)
        self._roll_metrics()
        self.roll.barMoved.connect(self.bar_moved)
        self.roll.barSelected.connect(self.select_bar)
        self.roll.insertRequested.connect(self.insert_bar_line)
        self.roll.deleteRequested.connect(self.delete_bar_line)
        self.transport_factory = None
        self.roll_host = None                            # set by the bridge window: show the piano roll as a dock
        self.roll_window = None                          # the piano roll lives in its own window (roll_window.py), opened on demand
        self.preview = QScrollArea()
        self.score_keys = score_keys.ScoreKeys(self)          # keyboard editing of the engraved score (score_keys.py)
        QShortcut(QKeySequence("Ctrl+K"), self, lambda: self.score_keys.set_on(not self.score_keys.on))
        self.preview.setWidgetResizable(True)
        self.preview_host = QWidget()
        self.preview_layout = QVBoxLayout(self.preview_host)
        self.preview_layout.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.preview.setWidget(self.preview_host)
        self.preview.verticalScrollBar().valueChanged.connect(self._note_manual_scroll)
        self.preview.setStyleSheet("background: #888;")
        self.splitter.addWidget(self.preview)
        self.splitter.setSizes([260, 700])
        self.body.setSizes([470, 1030])
        self._build_transport_bar()
        chrome.build_chrome(self)
        chrome.restore_layout(self)
        self.statusBar().showMessage("Open a recording to begin.")
        self.refresh_takes()

    # ---- transpose / names
    def transpose_edited(self, *_):
        self.to_key.blockSignals(True)
        self.to_key.setCurrentIndex(0)
        self.to_key.blockSignals(False)
        self.changed()

    def apply_target_key(self, index):
        if index <= 0:
            return
        if self.src_key is None:
            self.statusBar().showMessage("The key is still being detected - try again in a moment.")
            return
        semis = (tonic_pc(KEYS[index]) - self.src_key[0]) % 12
        if semis > 6:
            semis -= 12
        self.transpose.blockSignals(True)
        self.transpose.setValue(semis)
        self.transpose.blockSignals(False)
        self.changed()

    def _organ_names_preset(self, *_):
        choice = self.organ_names_set.currentText()
        if choice in core.NAME_SETS:
            manuals, pedal = core.NAME_SETS[choice]
            self.organ_names.setText(", ".join(manuals))
            self.organ_pedal_name = pedal
        self.organ_names.setEnabled(choice == "Custom")
        self._organ_changed()

    def _organ_changed(self, *_):
        """Names / manual count / pedal changed: relabel rows and track list, and engrave again (the names were only shown as a hint before)."""
        self.update_name_hint()
        self.changed(delay=0)

    def auto_layout(self):
        """Default stave layout from the notes: one voice in one clef -> solo; one voice across both -> grand staff;
        two or three voices with a pedal-range voice -> organ + pedal; four voices (S A T B) -> choir; more -> one stave per track."""
        by_voice = {}
        for n in self.notes:
            if n.ch != 9:
                by_voice.setdefault((n.track, n.ch), []).append(n.pitch)
        if not by_voice:
            return "grand"
        count = len(by_voice)
        if count == 1:
            pitches = next(iter(by_voice.values()))
            if min(pitches) >= 57:                                   # all above the bass clef (about A3 up)
                return "solo"
            if max(pitches) <= 60:                                   # all in the bass clef
                return "solo"
            return "grand"
        medians = sorted(sorted(p)[len(p) // 2] for p in by_voice.values())
        if count <= 3 and medians[0] < 48:
            return "organ"
        if count == 4:
            return "choir"
        return "voices" if count > 4 else "channels"

    def manual_label(self, slot, short=False):
        """Display name of a GrandOrgue manual slot (Pedal / Hauptwerk / Schwellwerk / Solowerk) from the organ names in use
        (English Great / Swell / Choir, German, French or custom). The slot itself - and the saved mapping - never change."""
        if slot == "Pedal":
            name = getattr(self, "organ_pedal_name", "Pedal") if hasattr(self, "organ_names_set") else "Pedal"
            name = core.NAME_SETS.get(self.organ_names_set.currentText(), (None, name))[1] if hasattr(self, "organ_names_set") else name
        else:
            order = [n for n, _p, _c in self.manuals if n != "Pedal"]
            names = [x.strip() for x in self.organ_names.text().split(",")] if hasattr(self, "organ_names") else []
            i = order.index(slot) if slot in order else -1
            name = names[i] if 0 <= i < len(names) and names[i] else slot
        return (name[:1] if slot == "Pedal" else name[:2]) if short else name

    EDIT_ITEM = "Edit custom layouts..."

    def _fill_layout_combo(self, select=None):
        """Built-in kinds, then your custom layouts, then the editor entry. `select` = a custom layout name to show."""
        box = self.layout_kind
        box.blockSignals(True)
        while box.count() > len(KINDS):
            box.removeItem(box.count() - 1)
        for lay in self.custom_layouts:
            box.addItem("Custom: " + lay["name"])
        box.addItem(self.EDIT_ITEM)
        if select is not None:
            names = [x["name"] for x in self.custom_layouts]
            if select in names:
                box.setCurrentIndex(len(KINDS) + names.index(select))
        box.blockSignals(False)
        self._last_layout = min(box.currentIndex(), box.count() - 2)

    def kind(self):
        """The chosen layout: a built-in kind name, or 'custom:<name>'."""
        i = self.layout_kind.currentIndex()
        if i < len(KINDS):
            return KINDS[i]
        j = i - len(KINDS)
        return "custom:" + self.custom_layouts[j]["name"] if j < len(self.custom_layouts) else KINDS[0]

    def current_custom(self):
        j = self.layout_kind.currentIndex() - len(KINDS)
        return self.custom_layouts[j] if 0 <= j < len(self.custom_layouts) else None

    def _layout_activated(self, index):
        if index != self.layout_kind.count() - 1:
            self._last_layout = index
            return
        from layout_editor import LayoutEditor
        dialog = LayoutEditor(self, self.custom_layouts)
        chosen = self.current_custom()
        name = chosen["name"] if chosen else None
        if dialog.exec():
            self.custom_layouts = dialog.result_layouts()
            layouts.save(self.settings, self.custom_layouts)
            self._fill_layout_combo(select=name)
            if self.layout_kind.currentIndex() >= self.layout_kind.count() - 1 or (name and self.current_custom() is None):
                self.layout_kind.blockSignals(True)
                self.layout_kind.setCurrentIndex(min(self._last_layout, len(KINDS) - 1))
                self.layout_kind.blockSignals(False)
        else:
            self.layout_kind.blockSignals(True)
            self.layout_kind.setCurrentIndex(self._last_layout)
            self.layout_kind.blockSignals(False)
        self.update_name_hint()
        self.changed()

    def _restore_layout(self, st):
        """Project restore: pick the saved layout by name (a custom layout missing here is added from the project)."""
        want = str(st.get("layout") or "")
        self.layout_kind.blockSignals(True)
        try:
            if want in KINDS:
                self.layout_kind.setCurrentIndex(KINDS.index(want))
            elif want.startswith("custom:"):
                name = want[7:]
                if name not in [x["name"] for x in self.custom_layouts]:
                    lay = layouts.normalise(st.get("layout_def"))
                    if lay:
                        self.custom_layouts.append(dict(lay, name=name))
                self._fill_layout_combo(select=name)
            elif self.layout_kind.currentIndex() >= self.layout_kind.count() - 1:
                self.layout_kind.setCurrentIndex(0)
        finally:
            self.layout_kind.blockSignals(False)

    def organ_params(self):
        choice = self.organ_names_set.currentText()
        pedal_name = core.NAME_SETS.get(choice, (None, "Pedal"))[1]
        return {"manuals": self.organ_manuals.value(), "names": [x.strip() for x in self.organ_names.text().split(",")],
                "pedal_name": pedal_name, "pedal": ("range", "bass", "off")[self.organ_pedal.currentIndex()],
                "custom": self.current_custom()}

    def update_name_hint(self, *_):
        kind = self.kind()
        if hasattr(self, "organ_box"):
            self.organ_box.setVisible(kind in ("organbass", "organx"))
            self.organ_manuals.setEnabled(kind == "organx")
            self.organ_pedal.setEnabled(kind == "organx")
        staves = core.make_staves(kind, self.split.value(), self.split2.value(), self.split3.value(), self.pedal.value(),
                                  self.notes, self.info.get("voice_names"), organ=self.organ_params())
        self.stave_names.setPlaceholderText(", ".join(s.name for s in staves))
        self.build_manual_rows(kind, staves)
        roll = getattr(self, "roll_window", None)
        panel = getattr(roll, "tracks", None)
        if panel is not None:
            panel.refresh()

    # ---- files
    def takes_folder(self):
        """The takes folder you chose, else the bridge's MIDI folder (where recordings are written), else <app>/midi."""
        return str(self.settings.value("takes", "") or getattr(self, "default_dir", "") or os.path.join(os.path.dirname(HERE), "midi"))

    def choose_takes(self):
        folder = QFileDialog.getExistingDirectory(self, "Takes folder", self.takes_folder())
        if folder:
            self.settings.setValue("takes", folder)
            self.refresh_takes()

    def refresh_takes(self):
        self.takes_list.clear()
        folder = self.takes_folder()
        if os.path.isdir(folder):
            names = sorted((n for n in os.listdir(folder) if n.lower().endswith((".mid", ".midi", ".kar"))), reverse=True)
            for name in names:
                item = self.takes_list.addItem(name)
                self.takes_list.item(self.takes_list.count() - 1).setData(Qt.ItemDataRole.UserRole, os.path.join(folder, name))

    def open_dialog(self):
        from open_midi import pick_midi                      # the same picker as the main window and the roll
        path = pick_midi(self, self.takes_folder(), recent_kinds=("MIDI", "MusicXML", "Project"), browse_filter="MIDI, MusicXML and projects (*.mid *.midi *.kar *.musicxml *.xml *.mxl *.ss);;MIDI (*.mid *.midi *.kar);;MusicXML (*.musicxml *.xml *.mxl);;Stave projects (*.ss)")
        if path:
            self.settings.setValue("last_dir", os.path.dirname(path))
            self.load(path)

    def click_page_area(self, page, x, y):
        """Clicking the engraved page away from the notes: the header (title / composer / arranger) opens its fields, the clef /
        key / stave-name area opens the Staves panel. True when it handled the click."""
        if page != 0 or not self.hits or not self.hits[0] or self.job_running:
            return False
        space = self.spaces[0] if self.spaces else 18.0
        top = min(h[1] for h in self.hits[0]) - 5 * space
        left = min(h[0] for h in self.hits[0]) - 2.5 * space
        width = self.page_dims[0][0]
        if y < top:
            field = "composer" if x > width * 0.62 else ("arranger" if x < width * 0.3 else "title")
            self.edit_header(field)
            return True
        if x < left:
            for act in self.panels_bar.actions() if getattr(self, "panels_bar", None) else []:
                if act.text() == "Staves":
                    act.trigger()
                    return True
        return False

    def click_stave(self, page, x, y):
        bands = self.stave_bands[page] if page < len(getattr(self, "stave_bands", [])) else []
        space = self.spaces[page] if page < len(self.spaces) else 18.0
        hit = next((b for b in bands if b["y0"] - 2 * space <= y <= b["y1"] + 2 * space and b["x0"] - 4 * space <= x <= b["x1"] + space), None)
        new = None if hit is None or hit["idx"] == self.sel_stave else hit["idx"]
        if new != self.sel_stave:
            self.sel_stave = new
            for w in self.page_widgets:
                w.update()
            if new is None:
                self.statusBar().showMessage("No stave selected", 2000)
            else:
                p = self.params()
                specs = core.make_staves(p["kind"], p["split"], p["split2"], p["split3"], p["pedal"], self.notes, self.info.get("voice_names"), organ=p.get("organ"))
                name = (p["names"][new] if new < len(p["names"]) and p["names"][new] else specs[new].name if new < len(specs) else f"stave {new + 1}")
                self.statusBar().showMessage(f"Stave selected: {name}  (click it again to deselect)", 4000)

    def edit_header(self, focus="title"):
        dlg = QDialog(self)
        dlg.setWindowTitle("Title, composer, arranger")
        form = QFormLayout(dlg)
        fields = {"title": self.title, "composer": self.composer, "arranger": self.arranger}
        edits = {}
        for key, label in (("title", "Title"), ("composer", "Composer"), ("arranger", "Arranger")):
            e = QLineEdit(fields[key].text())
            edits[key] = e
            form.addRow(label, e)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        form.addRow(buttons)
        edits[focus].setFocus()
        edits[focus].selectAll()
        if dlg.exec():
            for key, e in edits.items():
                fields[key].setText(e.text())

    def add_division(self):
        if self.selected_bar is None:
            self.statusBar().showMessage("Click a bar line (or the ruler) first, then add the label.")
            return
        self.divisions[self.selected_bar] = self.div_box.currentText()
        self._show_divisions()

    def clear_division(self):
        if self.selected_bar is not None:
            self.divisions.pop(self.selected_bar, None)
        self._show_divisions()

    def _show_divisions(self):
        self.div_list.setText("Division / coupler labels: " + (", ".join(f"bar {b + 1}: {t}" for b, t in sorted(self.divisions.items())) or "none"))
        self.changed(delay=100)

    def install_transport(self, widget):
        """Dock the app-wide MIDI transport bar on top of this window (main app only; standalone has none)."""
        from PySide6.QtWidgets import QToolBar
        bar = QToolBar("MIDI transport")
        bar.setObjectName("staveTransport")
        bar.setMovable(False)
        bar.addWidget(widget)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, bar)

    def ensure_roll(self):
        """Create the roll window once (no docking, no show)."""
        roll = self.roll_window
        if roll is None:
            import roll_window
            roll = self.roll_window = roll_window.RollWindow(self)
            if getattr(self, "transport_factory", None):
                roll.install_transport(self.transport_factory())
            self.refresh_roll()
            QTimer.singleShot(50, roll.center_on_notes)
        return roll

    def show_roll(self, *_):
        roll = self.ensure_roll()
        if getattr(self, "roll_host", None):                 # the bridge window docks it
            self.roll_host(roll)
            return
        roll.show()
        roll.raise_()
        roll.activateWindow()

    def open_solfa_entry(self):
        """Grid to type sol-fa voices bar by bar under the notes of the score (see solfa_entry.py)."""
        if not self.notes and not self.barmap.bar_count:
            self.statusBar().showMessage("Open a MIDI file first.")
            return
        from solfa_entry import SolfaEntry
        self._solfa_entry = SolfaEntry(self)
        self._solfa_entry.show()

    def audition(self, pitch, vel=80):
        """Hear one pitch on the organ (piano keys, velocity edits)."""
        ref = self.notes[-1] if self.notes else core.Note(0, 0, pitch, vel)
        av = getattr(self, "active_voice", None)
        probe = core.Note(0, 0, pitch, vel, av[1] if av else ref.ch, av[0] if av else ref.track)
        if self.chord_hook is None:
            self.statusBar().showMessage("No organ connected - start the bridge (or the Stave Station launcher) to hear notes.")
            return
        self.preview_pitch(pitch + self.hit_params.get("transpose", 0), probe, fallback=True)

    # ---- audition: hold a piano key, or scrub the audition line, and hear it on the organ for as long as the mouse is down
    def gate(self, on, items):
        if not items:
            return
        if self.gate_hook is not None:
            self.gate_hook(on, items)
        elif on and self.chord_hook is not None:
            self.chord_hook(items, 0.35)                   # older bridge: a short blip

    def _audition_items(self, pitch, vel=80):
        ref = self.notes[-1] if self.notes else core.Note(0, 0, pitch, vel)
        av = getattr(self, "active_voice", None)
        track, ch = (av[0], av[1]) if av else (ref.track, ref.ch)
        staves = self.staves_for_export()
        chans = core.stave_go_channels(pitch, ch, staves, track, -1, pitch < 48 and (track, ch) in core.TRACK_SPLIT) or [ch]
        return [(c, pitch, max(50, vel)) for c in chans]

    def audition_on(self, pitch, vel=80):
        if self.chord_hook is None and self.gate_hook is None:
            self.statusBar().showMessage("No organ connected - start the bridge (or the Stave Station launcher) to hear notes.")
            return
        self.audition_off()
        self._aud_items = self._audition_items(pitch, vel)
        self.gate(True, self._aud_items)

    def audition_off(self):
        if self._aud_items:
            self.gate(False, self._aud_items)
        self._aud_items = []

    def scrub_to(self, t):
        """Audition line at t seconds: sound exactly the notes under it, on the manuals the tracks are mapped to."""
        t = max(0.0, t)
        staves = self.staves_for_export()
        hidden = self.hidden_tracks
        want = {}
        for n in self.notes:
            if n.start <= t < n.end and (n.track, n.ch) not in hidden and not n.mute:
                for c in core.stave_go_channels(n.pitch, n.ch, staves, n.track, -1, id(n) in core.PEDAL_LEAD_IDS):
                    want[(c, n.pitch)] = max(50, n.vel)
        self.gate(False, [(c, p, 0) for c, p in self._scrub_on if (c, p) not in want])
        self.gate(True, [(c, p, v) for (c, p), v in want.items() if (c, p) not in self._scrub_on])
        self._scrub_on = set(want)
        self.roll.show_audition(t)
        self.statusBar().showMessage(f"Audition at {t:.2f} s: {len(want)} note{'s' if len(want) != 1 else ''} sounding", 2000)

    def scrub_end(self):
        self.gate(False, [(c, p, 0) for c, p in self._scrub_on])
        self._scrub_on = set()

    def set_audition_mode(self, on):
        self.audition_mode = bool(on)
        if not on:
            self.scrub_end()
            self.roll.show_audition(None)
        self.statusBar().showMessage("Audition: click or drag on the roll to hear the notes under the line." if on else "Audition off.", 4000)

    def add_bars(self, count=4):
        """Append empty bars (same length as the last one) after the final bar."""
        if not self.barmap.bar_count:
            return
        last = self.barmap.anchors[-1] - self.barmap.anchors[-2]
        anchors = list(self.barmap.anchors) + [self.barmap.anchors[-1] + last * (i + 1) for i in range(count)]
        beats = list(self.barmap.beats) + [self.barmap.beats[-1]] * count
        self.barmap = core.BarMap(anchors, beats)
        self.refresh_roll(keep_view=True)
        self.changed(delay=200)
        self.statusBar().showMessage(f"{count} bars added - now {self.barmap.bar_count} bars.")

    def ensure_bars(self):
        """Notes written (or stretched) past the last bar line get the bars they need."""
        if not self.notes or not self.barmap.bar_count:
            return
        end = max(n.end for n in self.notes)
        need = 0
        last = self.barmap.anchors[-1] - self.barmap.anchors[-2]
        while end > self.barmap.anchors[-1] + need * last - 1e-6 and need < 200:
            need += 1
        if need:
            anchors = list(self.barmap.anchors) + [self.barmap.anchors[-1] + last * (i + 1) for i in range(need)]
            self.barmap = core.BarMap(anchors, list(self.barmap.beats) + [self.barmap.beats[-1]] * need)

    def new_blank(self):
        """Start from nothing: N empty bars. (One placeholder note is written - click it, press Delete once you have your own notes.)"""
        from PySide6.QtWidgets import QInputDialog
        bars, ok = QInputDialog.getInt(self, "New blank score", "Number of bars:", 16, 1, 400)
        if not ok:
            return
        import tempfile, mido
        bpm = float(self.bpm.value() or 120)
        meter = self.meter.currentText()
        beats = TIME_SIGS.get(meter, 4)
        mid = mido.MidiFile(ticks_per_beat=480)
        track = mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=int(60_000_000 / bpm), time=0)])
        track.append(mido.Message("note_on", note=60, velocity=80, time=0))
        track.append(mido.Message("note_off", note=60, velocity=0, time=480))
        mid.tracks.append(track)
        path = os.path.join(tempfile.gettempdir(), "untitled.mid")
        mid.save(path)
        self.load(path)
        bar_sec = 60.0 / bpm * beats
        self.barmap = core.BarMap([i * bar_sec for i in range(bars + 1)], [beats] * bars)
        self.bar_grid, self.selected_bar = {}, None
        self.loaded_label.setText("  New blank score  ")
        self.title.setText("Untitled")
        chrome.set_tool(self, "add")
        self.refresh_roll()
        self.changed(delay=50)
        self.statusBar().showMessage("Blank score: choose the Add tool (A) and click the roll or the stave to write notes.")

    MEDIA_FILTER = "MIDI and MusicXML (*.mid *.midi *.kar *.musicxml *.xml *.mxl)"

    def load(self, path):
        """Open a MIDI / MusicXML file, or a .ss project (its linked MIDI plus every saved setting)."""
        import recent_files
        recent_files.add(path)
        self.flush_project()                                  # the file being left behind is saved first
        imported, state, proj = None, None, None
        if os.path.splitext(path)[1].lower() == project.EXT:
            proj = path
            state = project.load(proj)
            if state is None:
                QMessageBox.warning(self, "MIDI to Stave", f"That is not a readable Stave Station project:\n{proj}")
                return
            media = project.resolve_media(proj, state.get("midi"))
            if media is None and not state.get("notes"):
                media, _ = QFileDialog.getOpenFileName(self, "Where is the MIDI this project was made from?", os.path.dirname(proj),
                                                       self.MEDIA_FILTER)
                if not media:
                    return
            path = media
        else:
            sibling = project.default_path(path)
            if os.path.isfile(sibling):
                proj, state = sibling, project.load(sibling)
        if state and path and project.media_changed(state.get("midi"), path):
            box = QMessageBox(self)
            box.setWindowTitle("Project")
            box.setText(f"{os.path.basename(path)} has changed since this project was saved.")
            box.setInformativeText("Keep the saved settings (bar lines are found again and edited notes are dropped), "
                                   "or start fresh from the file? The old project file is kept as .bak.")
            keep = box.addButton("Keep settings", QMessageBox.ButtonRole.AcceptRole)
            box.addButton("Start fresh", QMessageBox.ButtonRole.DestructiveRole)
            box.exec()
            if box.clickedButton() is keep:
                state["_stale"] = True
            else:
                state = None
        try:
            if path is None:                                  # a project made from a blank score: its notes live in the .ss
                self.notes, self.info = [], {"tracks": [], "voice_names": {}}
            elif os.path.splitext(path)[1].lower() in (".musicxml", ".xml", ".mxl"):
                self.notes, self.info = core.load_musicxml(path)
                imported = self.info
            else:
                self.notes, self.info = core.load_midi(path)
        except Exception as exc:
            QMessageBox.warning(self, "MIDI to Stave", f"Could not read that file:\n{exc}")
            return
        self.clear_playback_pause()
        if self.stop_hook:
            self.stop_hook()                                  # loading while playing stops the old playback
        self.path = path
        if path and self.loaded_hook:
            try:
                self.loaded_hook(path)                            # the main window follows this file
            except Exception:
                pass
        self.project_path = proj or (project.default_path(path) if path else None)
        self.notes_edited, self._project_failed = False, False
        self.unsaved = False
        self.hl_bar = None
        self.load_lyrics()
        self.roll.set_playhead(None)
        self._to_top = True
        if self.roll_window is not None:
            QTimer.singleShot(250, self.roll_window.center_on_notes)      # fit the new file's notes in the roll
        self.preview.verticalScrollBar().setValue(0)
        try:
            self.roll.horizontalScrollBar().setValue(max(0, int(self.barmap.anchors[0] * self.roll.pps) - 8))      # bar 1 at the keys
        except Exception:
            self.roll.horizontalScrollBar().setValue(0)
        name = os.path.basename(path or proj)
        self.loaded_label.setText(f"  Loaded: {name}" + (f"  (project {os.path.basename(proj)})" if state else "") + "  ")
        self.hidden_tracks = set()
        if self.roll_window is None:
            QTimer.singleShot(0, self.show_roll)
        self.show_tracks()
        self.title.blockSignals(True)
        self.title.setText((imported or {}).get("title") or os.path.splitext(name)[0])
        self.title.blockSignals(False)
        self.setWindowTitle(f"MIDI to Stave - {name}")
        self.bar_grid = {}
        self.setters = []
        self.divisions = {}
        self.sel_notes, self.undo_stack, self.redo_stack = set(), [], []
        self.setter_list.clear()
        self.selected_bar = None
        self.src_key = None
        self.need_probe = True
        self.stave_names.blockSignals(True)
        self.stave_names.setText("")
        self.stave_names.blockSignals(False)
        if state:
            self.apply_project_state(state, path)
            return
        if imported:
            self.barmap = imported["barmap"]                 # the bar lines are already exact: nothing to detect
            if len(imported["names"]) > 1:
                self.layout_kind.blockSignals(True)
                self.layout_kind.setCurrentIndex(4)          # one stave per part
                self.layout_kind.blockSignals(False)
                self.stave_names.setText(", ".join(imported["names"]))
            self.update_name_hint()
            self._adopt_file_tempo()
            self.refresh_roll()
            self.changed(delay=50)
        else:
            self.layout_kind.blockSignals(True)
            self.layout_kind.setCurrentIndex(KINDS.index(self.auto_layout()))
            self.layout_kind.blockSignals(False)
            self.update_name_hint()
            self.detect_bars()
            self._adopt_file_tempo()
            self.import_setters(path)
        self.unsaved = False                                       # the set-up done while loading is not a change of the user's

    # ---- project file (.ss)
    PROJECT_TEXT = ("meter", "grid", "key", "page", "organ_names_set")                 # combo boxes stored by their text
    PROJECT_INDEX = ("layout_kind", "source", "organ_pedal")                           # combo boxes stored by position
    PROJECT_WIDGETS = ("follow", "triplets", "legato", "chord", "split", "split2", "split3", "pedal", "stave_names", "organ_manuals",
                       "organ_names", "hold", "dynamics", "dyn_bias", "title", "composer", "arranger", "scale", "transpose", "slurs",
                       "staccato", "final_bar", "sp_staff", "sp_group", "sp_system", "sp_note", "adv_multirest", "adv_multirest_n",
                       "adv_clef", "adv_rehearsal", "adv_registration", "adv_voices", "adv_nvoices", "adv_tidy", "adv_fast")

    @staticmethod
    def _widget_get(w):
        if isinstance(w, QCheckBox):
            return w.isChecked()
        if isinstance(w, QLineEdit):
            return w.text()
        return w.value()                                      # spin boxes and sliders

    @staticmethod
    def _widget_set(w, value):
        w.blockSignals(True)
        try:
            if isinstance(w, QCheckBox):
                w.setChecked(bool(value))
            elif isinstance(w, QLineEdit):
                w.setText(str(value))
            else:
                w.setValue(value)
        finally:
            w.blockSignals(False)

    def project_state(self, project_path):
        """Everything worth keeping, as plain data (see project.py for the file format)."""
        settings = {n: self._widget_get(getattr(self, n)) for n in self.PROJECT_WIDGETS}
        settings.update({n: getattr(self, n).currentText() for n in self.PROJECT_TEXT})
        settings.update({n: getattr(self, n).currentIndex() for n in self.PROJECT_INDEX})
        settings["layout"] = self.kind()                                 # restored by name (custom layouts by name + their data)
        if self.current_custom():
            settings["layout_def"] = self.current_custom()
        data = {"midi": project.link_for(self.path, project_path), "settings": settings,
                "bars": {"anchors": list(self.barmap.anchors), "beats": list(self.barmap.beats),
                         "grid": {int(b): project.grid_text(v) for b, v in self.bar_grid.items()}},
                "staves": {"manual_ticks": [{n: c.isChecked() for n, c in row.items() if n != "__reg__"} for row in self.manual_checks],
                           "registration": self.voice_reg},
                "tracks": {"hidden": sorted(self.hidden_tracks),
                           "map": {project.key_text(k): v for k, v in self.track_map.items()}},
                "setters": self.setters, "divisions": {int(b): t for b, t in self.divisions.items()},
                "pedal_marks": [[k[0], k[1], k[2], k[3], v] for k, v in self.signs.items()],
                "lyrics": self.lyrics}
        if self.notes_edited or not self.path:
            data["notes"] = [[n.start, n.end, n.pitch, n.vel, n.ch, n.track, n.stave, bool(n.mute)] for n in self.notes]
        return data

    def apply_project_state(self, state, path):
        """Put a saved project back: widgets without firing their signals, then one rebuild."""
        self._restoring = True
        try:
            stale = bool(state.get("_stale"))
            saved = state.get("notes")
            if saved and not stale:
                self.notes = [core.Note(*t) for t in saved]
                self.notes_edited = True
            st = state.get("settings") or {}
            for name in self.PROJECT_WIDGETS:
                if name in st:
                    self._widget_set(getattr(self, name), st[name])
            for name in self.PROJECT_TEXT:
                box = getattr(self, name)
                if name in st and box.findText(str(st[name])) >= 0:
                    box.blockSignals(True)
                    box.setCurrentText(str(st[name]))
                    box.blockSignals(False)
            for name in self.PROJECT_INDEX:
                box = getattr(self, name)
                if isinstance(st.get(name), int) and 0 <= st[name] < box.count():
                    box.blockSignals(True)
                    box.setCurrentIndex(st[name])
                    box.blockSignals(False)
            self._restore_layout(st)
            self.organ_names.setEnabled(self.organ_names_set.currentText() == "Custom")
            self.hidden_tracks = {tuple(h) for h in (state.get("tracks") or {}).get("hidden", [])}
            self.track_map = {project.key_parse(k): v for k, v in ((state.get("tracks") or {}).get("map") or {}).items()}
            self.voice_reg = list((state.get("staves") or {}).get("registration") or [])
            self.signs = {(int(a), int(b), int(c), float(d)): e for a, b, c, d, e in state.get("pedal_marks") or []}
            if state.get("lyrics"):
                self.lyrics = {str(k): list(v) for k, v in state["lyrics"].items()}
            self.update_name_hint()                           # rebuilds the manual rows (keeps voice_reg when the stave count matches)
            ticks = (state.get("staves") or {}).get("manual_ticks") or []
            if len(ticks) == len(self.manual_checks):
                for row, mine in zip(self.manual_checks, ticks):
                    for name, box in row.items():
                        if name != "__reg__" and name in mine:
                            box.setChecked(bool(mine[name]))
            self.show_tracks()
            bars = state.get("bars") or {}
            if bars.get("anchors") and not stale:
                self.barmap = core.BarMap(bars["anchors"], bars.get("beats"))
                self.bar_grid = {int(b): project.grid_parse(v) for b, v in (bars.get("grid") or {}).items()}
            else:
                self.detect_bars()
            self.setters = [dict(x, filename=sessionmeta.canonical_filename(x.get("filename", ""))) for x in state.get("setters") or []]
            self.divisions = {int(b): str(t) for b, t in (state.get("divisions") or {}).items()}
            self.refresh_setters()
            self._show_divisions()
            self._adopt_file_tempo()
            self.refresh_roll()
        finally:
            self._restoring = False
        self.changed(delay=50)
        self.statusBar().showMessage("Project restored: " + os.path.basename(self.project_path or ""), 5000)

    def save_project(self, path=None):
        """Write the project file now. Quiet on success; says so once in the status bar when the folder cannot be written."""
        path = path or self.project_path
        if not path or not self.notes or self._restoring:
            return False
        try:
            project.save(path, self.project_state(path))
        except OSError as exc:
            if not self._project_failed:
                self.statusBar().showMessage(f"Could not save the project file ({exc}). Use Save project as... for a folder you can write to.")
            self._project_failed = True
            return False
        self._project_failed, self.project_path = False, path
        return True

    def flush_project(self):
        if self.project_timer.isActive():
            self.project_timer.stop()
            self.save_project()

    def save_project_as(self):
        if not self.notes:
            return
        start = self.project_path or (project.default_path(self.path) if self.path else self._suggest(".ss"))
        path, _ = QFileDialog.getSaveFileName(self, "Save project", start, "Stave projects (*.ss)")
        if not path:
            return
        if not path.lower().endswith(project.EXT):
            path += project.EXT
        self.project_timer.stop()
        if self.save_project(path):
            self.unsaved = False
            self.statusBar().showMessage(f"Project saved: {path}")

    def save_now(self):
        """Save project: write the .ss now (Save project as... when the file has none yet)."""
        if not self.notes:
            return False
        if not self.project_path:
            self.save_project_as()
            return not self.unsaved
        self.project_timer.stop()
        ok = self.save_project()
        if ok:
            self.unsaved = False
            self.statusBar().showMessage(f"Project saved: {self.project_path}")
        return ok

    def confirm_discard(self, parent=None):
        """True when it is fine to close: nothing unsaved, or the user saved / exported / chose to discard. False = stay open."""
        if not (self.unsaved and self.notes):
            return True
        box = QMessageBox(parent or self)
        box.setIcon(QMessageBox.Icon.Warning)
        box.setWindowTitle("Unsaved changes")
        name = os.path.basename(self.path) if self.path else "this score"
        box.setText(f"You changed {name} in the Stave Station / Piano Roll.")
        box.setInformativeText("Save the project (.ss), export the edited MIDI, or discard the changes?")
        save = box.addButton("Save project", QMessageBox.ButtonRole.AcceptRole)
        export = box.addButton("Export MIDI...", QMessageBox.ButtonRole.ActionRole)
        box.addButton("Discard", QMessageBox.ButtonRole.DestructiveRole)
        cancel = box.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(save)
        box.setEscapeButton(cancel)
        box.exec()
        clicked = box.clickedButton()
        if clicked is save:
            return bool(self.save_now())
        if clicked is export:
            return bool(self.save_edited_midi())
        return clicked is not cancel

    def open_project_dialog(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open project", self.settings.value("last_dir", self.takes_folder()),
                                              "Stave projects (*.ss)")
        if path:
            self.settings.setValue("last_dir", os.path.dirname(path))
            self.load(path)

    def _adopt_file_tempo(self):
        """A newly opened file sets the session BPM to its own average tempo (no undo step): playback then starts as written."""
        try:
            self.tempo_controller.adopt_file_tempo(self.barmap.average_bpm())
        except Exception:
            pass

    def _track_toggled(self, item):
        key = item.data(Qt.ItemDataRole.UserRole)
        if key is None:
            return
        (self.hidden_tracks.discard if item.checkState() == Qt.CheckState.Checked else self.hidden_tracks.add)(key)
        self.changed()
        self.refresh_roll(keep_view=True)

    def set_all_tracks(self, show):
        self.track_list.blockSignals(True)
        for i in range(self.track_list.count()):
            item = self.track_list.item(i)
            key = item.data(Qt.ItemDataRole.UserRole)
            if key is not None:
                item.setCheckState(Qt.CheckState.Checked if show else Qt.CheckState.Unchecked)
                (self.hidden_tracks.discard if show else self.hidden_tracks.add)(key)
        self.track_list.blockSignals(False)
        self.changed()
        self.refresh_roll(keep_view=True)

    def only_current_track(self):
        cur = self.track_list.currentItem()
        if cur is None or cur.data(Qt.ItemDataRole.UserRole) is None:
            return
        self.set_all_tracks(False)
        cur.setCheckState(Qt.CheckState.Checked)

    def sync_track_info(self):
        """Keep info["tracks"] (the list in the Quantise / Tracks panels) in step with the notes: tracks made by 'Add track' or
        'Extract the bass', moved channels and edited note counts all show up."""
        live = {}
        for n in self.notes:
            live.setdefault((n.track, n.ch), []).append(n.pitch)
        names = self.info.setdefault("voice_names", {})
        rows, seen = [], set()
        for r in self.info.get("tracks", []):
            if r.get("channel") is None:
                rows.append(r)
                continue
            key = (r["track"], r["channel"])
            if key in live:
                pitches = live[key]
                r.update(notes=len(pitches), lo=min(pitches), hi=max(pitches))
                rows.append(r)
                seen.add(key)
        for key in sorted(set(live) - seen):
            pitches = live[key]
            rows.append({"track": key[0], "name": names.get(key, ""), "channel": key[1], "program": None, "instrument": "",
                         "notes": len(pitches), "lo": min(pitches), "hi": max(pitches)})
        for r in rows:
            key = (r["track"], r.get("channel"))
            if names.get(key) and key in live:
                r["name"] = names[key]
        self.info["tracks"] = sorted(rows, key=lambda r: (r["track"], -1 if r.get("channel") is None else r["channel"]))

    def show_tracks(self):
        self.sync_track_info()
        names = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
        note = lambda p: f"{names[p % 12]}{p // 12 - 1}"
        self.track_list.blockSignals(True)
        self.track_list.clear()
        for r in self.info.get("tracks", []):
            label = f'T{r["track"] + 1}  "{r["name"]}"' if r["name"] else f'T{r["track"] + 1}'
            if r["channel"] is None:
                self.track_list.addItem(f"{label}  (empty)")
            else:
                inst = f'  {r.get("instrument")}' if r.get("instrument") else ""
                item = QListWidgetItem(f'{label}  ch{r["channel"] + 1}{inst}  {r["notes"]} notes  {note(r["lo"])}-{note(r["hi"])}')
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Unchecked if (r["track"], r["channel"]) in self.hidden_tracks else Qt.CheckState.Checked)
                item.setData(Qt.ItemDataRole.UserRole, (r["track"], r["channel"]))
                self.track_list.addItem(item)
        self.track_list.blockSignals(False)
        panel = getattr(getattr(self, "roll_window", None), "tracks", None)
        if panel is not None:
            panel.refresh()

    # ---- organ setters
    def import_setters(self, path):
        self.setters = []
        for t, filename, internal_id, name in sessionmeta.read_markers(path):
            bar = self.barmap.bar_of_beat(self.barmap.sec_to_beat(t))
            self.setters.append({"bar": int(bar), "filename": sessionmeta.canonical_filename(filename), "id": internal_id, "name": name})
        self.refresh_setters()

    def setter_label(self, x):
        """Text printed over the score for a setter change: "012 Name", or the registration in organists' shorthand."""
        plain = f'{x["id"]} {x["name"]}'
        if not self.adv_registration.isChecked():
            return plain
        cache = self.__dict__.setdefault("_reg_cache", {})
        key = (x["filename"], x["id"])
        if key not in cache:
            combo = next((c for c in sessionmeta.load_combos() if c["filename"] == x["filename"] and c["internal_id"] == x["id"]), None)
            cache[key] = sessionmeta.registration_text(combo["switch_paths"]) if combo else ""
        return f'{x["name"]}  -  {cache[key]}' if cache[key] else plain

    def refresh_setters(self):
        self.setters.sort(key=lambda x: x["bar"])
        self.setter_list.clear()
        for x in self.setters:
            self.setter_list.addItem(f'Bar {x["bar"] + 1}: {x["id"]} {x["name"]}  [{x["filename"]}]')
        self.changed(delay=100)

    def add_setter(self):
        if not self.combos:
            QMessageBox.information(self, "Setters", "No setter list found. Put the stave editor inside the Scripts folder "
                                    "(next to config.yaml and the Combinations folder).")
            return
        bar = self.selected_bar if self.selected_bar is not None else 0
        dialog = SetterPicker(self.combos, bar + 1, max(1, self.barmap.bar_count), self)
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.choice:
            c = dialog.choice
            self.setters = [x for x in self.setters if x["bar"] != dialog.bar() - 1]      # one setter per bar
            self.setters.append({"bar": dialog.bar() - 1, "filename": c["filename"], "id": c["internal_id"], "name": c["name"]})
            self.refresh_setters()

    def remove_setter(self):
        row = self.setter_list.currentRow()
        if 0 <= row < len(self.setters):
            del self.setters[row]
            self.refresh_setters()

    def build_manual_rows(self, kind, staves):
        """One row per stave with a check box per manual (Pedal, Hauptwerk, Schwellwerk, Solowerk). Several ticks = the
        stave plays those manuals together. Keeps earlier ticks while the stave count stays the same."""
        old = [{n: c.isChecked() for n, c in row.items() if n != '__reg__'} for row in self.manual_checks]
        while self.manual_rows.count():
            item = self.manual_rows.takeAt(0)
            if item.layout():
                while item.layout().count():
                    w = item.layout().takeAt(0).widget()
                    if w:
                        w.deleteLater()
            elif item.widget():
                item.widget().deleteLater()
        keep_reg = self.voice_reg if len(self.voice_reg) == len(staves) else [[] for _ in staves]
        self.manual_checks, self.voice_reg = [], keep_reg
        defaults = {"Pedal": ("Pedal",), "Manual II": ("Schwellwerk",), "Left hand": ("Schwellwerk",)}
        slots = ("Hauptwerk", "Schwellwerk", "Solowerk")           # GrandOrgue manual slots in order; display names are separate
        for i, spec in enumerate(staves):
            row = QHBoxLayout()
            sugg = self._suggest_voice(spec)
            role = getattr(spec, "role", "")
            if role == "pedal":
                defaults[spec.name] = ("Pedal",)
            elif role.startswith("manual:"):
                defaults[spec.name] = (slots[min(int(role.split(":")[1]), len(slots) - 1)],)
            label = QLabel(spec.name)
            label.setToolTip(getattr(self, "voice_hint", {}).get(spec.name, ""))
            row.addWidget(label)
            checks = {}
            for name, _path, _ch in self.manuals:
                box = QCheckBox(self.manual_label(name, short=True))
                box.setToolTip(f"{self.manual_label(name)}: MIDI channel {self.manual_channel[name]}")
                if len(old) == len(staves) and old[i]:
                    box.setChecked(old[i].get(name, False))
                else:
                    box.setChecked(name in (sugg or defaults.get(spec.name, ("Hauptwerk",))))
                checks[name] = box
                row.addWidget(box)
            if kind == "voices" and i == len(staves) - 1 and spec.clef == "bass" and len(staves) > 1:
                for name, box in checks.items():
                    box.setChecked(name == "Pedal")
            reg = QPushButton("Reg: " + self._reg_text(keep_reg[i]))
            reg.setToolTip("Registration for this voice, bar by bar: a setter's stops or individual stops")
            reg.clicked.connect(lambda _=False, idx=i: self.pick_voice_reg(idx))
            row.addWidget(reg)
            checks["__reg__"] = reg
            self.manual_checks.append(checks)
            self.manual_rows.addLayout(row)

    def _suggest_voice(self, spec):
        """Manuals suggested by what the file says this voice is (track name, GM program, register); None when unknown."""
        if not getattr(spec, "voices", None):
            return None
        track, ch = spec.voices[0]
        row = next((r for r in self.info.get("tracks", []) if r["track"] == track and r["channel"] == ch), None)
        mine = sorted(n.pitch for n in self.notes if (n.track, n.ch) == (track, ch)) or [60]
        name = (row or {}).get("name") or spec.name
        manuals, stops, why = sessionmeta.suggest(name, (row or {}).get("program"), mine[len(mine) // 2])
        spec_tip = ", ".join(s["name"] for s in sessionmeta.suggest_stops(manuals[0], stops)[:6])
        self.statusBar().showMessage(f"{spec.name}: {'/'.join(manuals)} ({why})" + (f" - suggested stops: {spec_tip}" if spec_tip else ""), 6000)
        self.voice_hint = getattr(self, "voice_hint", {})
        self.voice_hint[spec.name] = f"{'/'.join(manuals)} suggested from {why}" + (f"\nSuggested stops: {spec_tip}" if spec_tip else "")
        return manuals

    @staticmethod
    def _reg_text(entries):
        return "-" if not entries else f"{len(entries)} change{'s' if len(entries) != 1 else ''}"

    def pick_voice_reg(self, index):
        dialog = VoiceRegDialog(self, index)
        dialog.exec()
        self.manual_checks[index]["__reg__"].setText("Reg: " + self._reg_text(self.voice_reg[index]))
        self.changed(delay=100)

    def manual_of_stop(self, path):
        number = int(path.split("/")[1])
        return self.manuals[number][0] if 0 <= number < len(self.manuals) else None

    def voice_markers(self):
        """Registration markers per voice and bar. 'setter' entries give the manuals the voice plays that setter's
        stops; 'stops' entries set the named stops of their own manual exactly. Both apply from that bar on."""
        cum = self.barmap.cumulative()
        marks = []
        groups = [(entries, {name: _Ticked(True) for name in (m.get("manuals", []) + (["Pedal"] if m.get("bass_split") else []))}) for m in self.track_map.values()
                  for entries in [m.get("reg", [])]]
        for entries, checks in list(zip(self.voice_reg, self.manual_checks)) + groups:
            for e in entries or []:
                beat = float(cum[min(e["bar"], len(cum) - 1)])
                if e["kind"] == "setter":
                    for name, box in checks.items():
                        if name != "__reg__" and box.isChecked():
                            marks.append((beat, sessionmeta.format_reg(name, e["filename"], e["id"], e["name"])))
                else:
                    groups = {}
                    for path in e["paths"]:
                        groups.setdefault(self.manual_of_stop(path), []).append(path)
                    for manual, paths in groups.items():
                        if manual:
                            marks.append((beat, sessionmeta.format_stops(manual, paths, e.get("label", ""))))
        return marks

    # ---- hear it on the organ (needs the bridge: open the editor with its "Stave editor" button)
    def play_on_organ(self, selection_only=False, offset=None):
        if not self.notes:
            return
        if offset is None or offset is False:               # Play after Pause carries on from where it paused
            offset = 0.0 if selection_only else float(getattr(self, "_paused_at", None) or 0.0)
        self._paused_at = None
        notes = self.selected_notes() if selection_only else self.notes
        if not notes:
            self.statusBar().showMessage("Select some notes first.")
            return
        if self.play_hook is None:
            self.statusBar().showMessage("Open the stave editor from the bridge (Stave editor button) to play on the organ.")
            return
        folder = getattr(self, "default_dir", "") or os.path.join(os.path.dirname(HERE), "midi")
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, "_preview.mid")
        hidden = self.hidden_tracks                       # what you see on the stave is what you hear
        notes = [n for n in notes if (n.track, n.ch) not in hidden and not n.mute]
        quant = None
        if (not selection_only and self.play_quantised.isChecked() and self.qnotes and not self.job_dirty
                and not self.job_running):                 # the quantised score, in the stave's key (transpose) as engraved
            quant = [q for q in self.qnotes if (q.track, q.ch) not in hidden
                     and not (0 <= q.src < len(self.notes) and self.notes[q.src].mute)]
        core.export_fixed_midi(notes, self.barmap, path,       # preview: written at the file's own average tempo; the player scales it to the session BPM
                               quantised=quant, staves=self.staves_for_export(),
                               markers=[] if selection_only else self.setter_markers() + self.voice_markers(),
                               transpose=self.transpose.value())
        try:
            self.play_hook(path, offset)
        except TypeError:
            self.play_hook(path)
        self.statusBar().showMessage("Playing on the organ" + (f" from {offset:.1f} s" if offset else ""))

    def write_organ_file(self, path):
        """Write exactly what Play sends to the organ (visible tracks, quantised if the toggle says so, setter + registration markers)."""
        hidden = self.hidden_tracks
        notes = [n for n in self.notes if (n.track, n.ch) not in hidden and not n.mute]
        quant = None
        if self.play_quantised.isChecked() and self.qnotes and not self.job_dirty and not self.job_running:
            quant = [q for q in self.qnotes if (q.track, q.ch) not in hidden and not (0 <= q.src < len(self.notes) and self.notes[q.src].mute)]
        core.export_fixed_midi(notes, self.barmap, path, quantised=quant, staves=self.staves_for_export(),
                               markers=self.setter_markers() + self.voice_markers(), transpose=self.transpose.value())

    def stop_on_organ(self, *_):
        self.clear_playback_pause()                            # Stop rewinds; Space / Pause keeps the place
        if self.stop_hook:
            self.stop_hook()

    def pause_on_organ(self):
        t = self.pos_hook() if self.pos_hook else None
        if t is not None:
            self._paused_at = float(t)
            self.statusBar().showMessage("Paused - press Play (or Space) to carry on")
        if self.pause_hook:
            self.pause_hook()
        elif self.stop_hook:
            self.stop_hook()

    def clear_playback_pause(self):
        self._paused_at = None

    def staves_for_export(self):
        p = self.params()
        staves = core.make_staves(p["kind"], p["split"], p["split2"], p["split3"], p["pedal"], self.notes,
                                  self.info.get("voice_names"), organ=p.get("organ"))
        for spec, checks in zip(staves, self.manual_checks):
            spec.go_chs = tuple(self.manual_channel[n] for n, box in checks.items() if box.isChecked())   # none ticked = not written
        core.TRACK_ROUTES = {k: tuple(self.manual_channel[n] for n in m["manuals"] if n in self.manual_channel)
                             for k, m in self.track_map.items() if m.get("manuals")}
        core.TRACK_SPLIT = {}
        for k, m in self.track_map.items():                       # "lowest note on the pedal, the rest on other manuals"
            split = m.get("bass_split")
            if split and split.get("rest") and "Pedal" in self.manual_channel:
                core.TRACK_SPLIT[k] = ((self.manual_channel["Pedal"],), tuple(self.manual_channel[n] for n in split["rest"] if n in self.manual_channel))
        leads = []
        for k in core.TRACK_SPLIT:
            limit = self.track_map[k]["bass_split"].get("limit", 55)
            leads += core.pedal_leads(self.notes, [k], self.chord.value() / 1000.0, limit)
        core.PEDAL_LEAD_IDX = {i for i, _n in leads}
        core.PEDAL_LEAD_IDS = {id(n) for _i, n in leads}
        return staves

    def setter_markers(self):
        cum = self.barmap.cumulative()
        return [(float(cum[min(x["bar"], len(cum) - 1)]), sessionmeta.format_marker(x["filename"], x["id"], x["name"]))
                for x in self.setters]

    # ---- bar editing
    def _roll_metrics(self):
        """Piano roll drawing options (edge smoothing, picture scaling, OpenGL viewport) from the GUI metrics; re-applied when they change."""
        import gui_metrics
        import themes
        gui_metrics.apply_roll(self.roll)
        if not getattr(self, "_roll_metrics_hooked", False):
            self._roll_metrics_hooked = True
            themes.bus.changed.connect(lambda: gui_metrics.apply_roll(self.roll))

    def detect_bars(self, *_):
        if not self.notes:
            return
        bpb = TIME_SIGS[self.meter.currentText()]
        bpm = self.bpm.value() or None
        try:
            self.barmap = core.estimate_bars(self.notes, bpb, bpm, follow=self.follow.value() / 100.0)
        except Exception:                                      # too few notes to find a beat: one plain bar at the given tempo
            end = max(n.end for n in self.notes)
            bar_sec = 60.0 / (bpm or 100.0) * bpb
            self.barmap = core.BarMap([i * bar_sec for i in range(int(end // bar_sec) + 2)], [bpb] * (int(end // bar_sec) + 1))
        self.bar_grid = {}
        self.selected_bar = None
        self.refresh_roll()
        self.changed(delay=50)

    def shift_downbeat(self, step):
        if self.barmap.bar_count < 2:
            return
        period = (self.barmap.anchors[-1] - self.barmap.anchors[0]) / sum(self.barmap.beats)
        anchors = [a + step * period * 1.0 for a in self.barmap.anchors]
        self.barmap = core.BarMap(anchors, self.barmap.beats)
        self.refresh_roll()
        self.changed(delay=50)

    def select_bar(self, index):
        self.selected_bar = index if index < self.barmap.bar_count else None
        if self.selected_bar is None:
            self.sel_label.setText("Last bar line - select a bar line before it")
            return
        self.sel_label.setText(f"Bar {self.selected_bar + 1} selected (its start is the line you picked)")
        self.bar_beats.blockSignals(True)
        self.bar_beats.setValue(self.barmap.beats[self.selected_bar])
        self.bar_beats.blockSignals(False)
        override = self.bar_grid.get(self.selected_bar)
        index = {None: 0, Fraction(1, 2): 1, Fraction(1, 4): 2, Fraction(1, 8): 3, Fraction(1, 16): 4, "t": 5}.get(override, 0)
        self.bar_grid_box.blockSignals(True)
        self.bar_grid_box.setCurrentIndex(index)
        self.bar_grid_box.blockSignals(False)
        self.roll.select(self.selected_bar)
        self.highlight_bar(self.selected_bar, "#2a6df0")            # show the bar in the score and go there
        self.scroll_to_bar(self.selected_bar, always=True)

    def bar_moved(self, index, seconds):
        anchors = list(self.barmap.anchors)
        anchors[index] = seconds
        self.barmap = core.BarMap(anchors, self.barmap.beats)
        self.refresh_roll(keep_view=True)
        self.changed(delay=80)

    def nudge_selected(self, delta):
        if self.selected_bar is None:
            return
        anchors = list(self.barmap.anchors)
        i = self.selected_bar
        lo = anchors[i - 1] + 0.05 if i > 0 else -1e9
        hi = anchors[i + 1] - 0.05
        anchors[i] = max(lo, min(hi, anchors[i] + delta))
        self.barmap = core.BarMap(anchors, self.barmap.beats)
        self.refresh_roll(keep_view=True)
        self.changed(delay=120)

    def bar_beats_changed(self, value):
        if self.selected_bar is None or self.selected_bar >= self.barmap.bar_count:
            return
        beats = list(self.barmap.beats)
        beats[self.selected_bar] = float(value)
        self.barmap = core.BarMap(self.barmap.anchors, beats)
        self.changed(delay=200)

    def bar_grid_changed(self, index):
        if self.selected_bar is None:
            return
        value = [None, Fraction(1, 2), Fraction(1, 4), Fraction(1, 8), Fraction(1, 16), "t"][index]
        if value is None:
            self.bar_grid.pop(self.selected_bar, None)
        else:
            self.bar_grid[self.selected_bar] = value
        self.changed(delay=100)

    def insert_bar_line(self, seconds):
        anchors, beats = list(self.barmap.anchors), list(self.barmap.beats)
        import bisect
        i = bisect.bisect_right(anchors, seconds)
        if i <= 0 or i >= len(anchors):
            return
        whole = beats[i - 1]
        share = (seconds - anchors[i - 1]) / (anchors[i] - anchors[i - 1])
        first = max(0.5, round(whole * share * 2) / 2)
        anchors.insert(i, seconds)
        beats[i - 1:i] = [first, max(0.5, whole - first)]
        self.barmap = core.BarMap(anchors, beats)
        self.bar_grid = {}
        self.refresh_roll(keep_view=True)
        self.changed(delay=50)

    def delete_bar_line(self, index):
        anchors, beats = list(self.barmap.anchors), list(self.barmap.beats)
        if index <= 0 or index >= len(anchors) - 1:
            return
        del anchors[index]
        beats[index - 1:index + 1] = [beats[index - 1] + beats[index]]
        self.barmap = core.BarMap(anchors, beats)
        self.bar_grid = {}
        self.refresh_roll(keep_view=True)
        self.changed(delay=50)

    # ---- roll + preview
    # ---- note editor (piano roll): select / drag / arrows / double-click to add / right-click menu, with undo
    LENGTHS = (("Whole note (semibreve)", 4.0), ("Dotted half", 3.0), ("Half note (minim)", 2.0),
               ("Dotted quarter", 1.5), ("Quarter note (crotchet)", 1.0), ("Dotted eighth", 0.75),
               ("Eighth note (quaver)", 0.5), ("Sixteenth (semiquaver)", 0.25), ("Thirty-second", 0.125),
               ("Sixty-fourth", 0.0625))

    def _snapshot(self):
        return [(n.start, n.end, n.pitch, n.vel, n.ch, n.track, n.stave, n.mute) for n in self.notes]

    def _restore(self, snap):
        self.notes_edited = True
        self.notes[:] = [core.Note(*t) for t in snap]
        self.sel_notes = set()
        self.after_edit()

    def push_undo(self):
        self.unsaved = True
        self.notes_edited = True                            # the piano roll differs from the MIDI: the project keeps the notes
        self.undo_stack.append(self._snapshot())
        del self.undo_stack[:-100]
        self.redo_stack.clear()

    def undo(self):
        if self.undo_stack:
            self.redo_stack.append(self._snapshot())
            self._restore(self.undo_stack.pop())

    def redo(self):
        if self.redo_stack:
            self.undo_stack.append(self._snapshot())
            self._restore(self.redo_stack.pop())

    def after_edit(self):
        self.ensure_bars()
        self.notes.sort(key=lambda n: (n.start, n.pitch))
        self.refresh_roll(keep_view=True)
        self.changed(delay=150)
        self.repaint_ghosts()

    @staticmethod
    def _diatonic(pitch):
        return (pitch // 12) * 7 + (0, 0, 1, 1, 2, 3, 3, 4, 4, 5, 5, 6)[pitch % 12]

    def ghost_points(self, page):
        """Pending note heads for the notes added since the page on screen was engraved: [(x, y)] in SVG units.
        Position: the nearest engraved head in time and pitch, shifted by the diatonic distance (one staff space = two steps)."""
        shown = getattr(self, "shown_ids", None)
        if shown is None or page >= len(self.hits) or not self.hits[page] or page >= len(self.spaces):
            return []
        space, transpose, out = self.spaces[page], self.hit_params.get("transpose", 0), []
        for n in self.notes:
            if id(n) in shown:
                continue
            beat, pitch = self.barmap.sec_to_beat(n.start), n.pitch + transpose
            ref, cost = None, 1e9
            for h in self.hits[page]:
                c = abs(h[3] - beat) * 3.0 + abs(h[2] - pitch) / 6.0
                if c < cost:
                    ref, cost = h, c
            if ref is None or cost > 24:
                continue
            nxt = [h for h in self.hits[page] if h[3] > ref[3] + 0.01 and abs(h[1] - ref[1]) < space * 14]
            x = ref[0]
            if nxt and beat != ref[3]:
                h2 = min(nxt, key=lambda h: h[3])
                x += (h2[0] - ref[0]) * (beat - ref[3]) / max(0.01, h2[3] - ref[3])
            y = ref[1] - (self._diatonic(pitch) - self._diatonic(ref[2])) * space / 2.0
            out.append((x, y))
        return out

    def repaint_ghosts(self):
        for w in getattr(self, "page_widgets", []):
            w.update()

    def selected_notes(self):
        return [n for n in self.notes if id(n) in self.sel_notes]

    def select_note(self, note, add):
        if note is None:
            self.sel_notes = set()
        elif add:
            self.sel_notes ^= {id(note)}
        elif id(note) not in self.sel_notes:
            self.sel_notes = {id(note)}
        self.roll.apply_selection(self.sel_notes)
        self.mark_score()

    # ---- the engraved score as an editor: note heads -> notes
    def _note_of_hit(self, hit):
        """Hit (x, y, pitch, beat, id) -> the source core.Note it shows, or None."""
        transpose = self.hit_params.get("transpose", 0)
        pitch, beat = hit[2] - transpose, hit[3]
        best, gap = None, 1e9
        for q in self.qnotes:
            if q.pitch == pitch and q.src >= 0 and abs(float(q.start) - beat) < gap and float(q.start) - 0.05 <= beat < float(q.end) + 0.05:
                best, gap = q, abs(float(q.start) - beat)
        if best is None:                                   # fall back to the nearest onset of that pitch
            for q in self.qnotes:
                if q.pitch == pitch and q.src >= 0 and abs(float(q.start) - beat) < min(gap, 0.6):
                    best, gap = q, abs(float(q.start) - beat)
        return self.notes[best.src] if best is not None and best.src < len(self.notes) else None

    def hit_at(self, page, x, y):
        if self.job_running or self.job_dirty or page >= len(self.hits):
            return None                                    # the page is being redrawn: positions are stale
        near, gap = None, (9.0 * self.page_dims[page][0] / self.page_dims[page][0]) ** 2   # 9 SVG units = one staff space
        for hit in self.hits[page]:
            d = (hit[0] - x) ** 2 + (hit[1] - y) ** 2
            if d < gap:
                near, gap = hit, d
        return self._note_of_hit(near) if near else None

    def select_in_rect(self, page, x0, y0, x1, y1, add):
        if self.job_running or self.job_dirty or page >= len(self.hits):
            return
        found = set(self.sel_notes) if add else set()
        for hit in self.hits[page]:
            if x0 <= hit[0] <= x1 and y0 <= hit[1] <= y1:
                n = self._note_of_hit(hit)
                if n is not None:
                    found.add(id(n))
        self.sel_notes = found
        self.roll.apply_selection(self.sel_notes)
        self.mark_score()

    @staticmethod
    def pitch_name(m):
        return ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"][m % 12] + str(m // 12 - 1)

    def _build_sign_palette(self):
        """A second toolbar row: marks you drag onto note heads (Toe ^, Heel U)."""
        from PySide6.QtWidgets import QToolBar
        from PySide6.QtGui import QDrag
        from PySide6.QtCore import QMimeData
        bar = QToolBar("Signs")
        bar.setMovable(False)
        self.addToolBarBreak(Qt.ToolBarArea.TopToolBarArea)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, bar)
        bar.addWidget(QLabel("  Drag onto a note:  "))

        class SignButton(QPushButton):
            def mouseMoveEvent(inner, event):
                if event.buttons() & Qt.MouseButton.LeftButton:
                    drag = QDrag(inner)
                    mime = QMimeData()
                    mime.setText(inner.property("sign"))
                    drag.setMimeData(mime)
                    drag.setPixmap(inner.grab())
                    drag.exec(Qt.DropAction.CopyAction)
                else:
                    super().mouseMoveEvent(event)

        for text, sign, tip in (("^  Toe", "sign:toe", "Pedal toe (Spitze): drag onto a pedal note"),
                                ("U  Heel", "sign:heel", "Pedal heel (Absatz): drag onto a pedal note"),
                                ("x  Clear", "sign:none", "Drag onto a note to remove its pedal mark")):
            btn = SignButton(text)
            btn.setProperty("sign", sign)
            btn.setToolTip(tip)
            bar.addWidget(btn)
        bar.addWidget(QLabel("   Drag a note head up / down to change its pitch (you hear it), sideways to move it in time."))

    # ---- direct manipulation helpers (drag note heads, drop pedal marks)
    @staticmethod
    def _sign_key(n):
        return (n.track, n.ch, n.pitch, round(n.start, 3))

    def sign_params(self):
        out = {}
        for q in self.qnotes:
            if 0 <= q.src < len(self.notes):
                sign = self.signs.get(self._sign_key(self.notes[q.src]))
                if sign:
                    out[(int(q.pitch), round(float(q.start), 3))] = sign
        return out

    def tool_click(self, note, t=None):
        """The active tool acts on a clicked note. True when it did (so the click is not also a selection)."""
        tool = getattr(self, "tool", "select")
        if tool == "erase":
            self.delete_notes([note])
        elif tool == "mute":
            self.set_mute([note], not note.mute)
        elif tool == "slice" and t is not None:
            self.slice_note(note, t)
        elif tool == "slice":
            return False
        elif tool in ("toe", "heel"):
            self.apply_sign(note, tool)
        else:
            return False
        return True

    def apply_sign(self, note, sign):
        key = self._sign_key(note)
        if sign in ("toe", "heel", "slide") or (sign and sign.startswith("f:")):
            self.signs[key] = sign
        else:
            self.signs.pop(key, None)
        self.changed(delay=60)
        self.statusBar().showMessage({"toe": "Toe mark (^) added", "heel": "Heel mark (U) added"}.get(sign, "Pedal mark removed"), 3000)

    def hit_near(self, page, x, y, radius_spaces=1.6):
        """Nearest engraved note head to (x, y) -> (hit, note) or (None, None)."""
        if self.job_running or self.job_dirty or page >= len(self.hits):
            return None, None
        space = self.spaces[page] if page < len(self.spaces) else 18.0
        near, gap = None, (radius_spaces * space) ** 2
        for hit in self.hits[page]:
            d = (hit[0] - x) ** 2 + (hit[1] - y) ** 2
            if d < gap:
                near, gap = hit, d
        return (near, self._note_of_hit(near)) if near else (None, None)

    def drag_plan(self, page, hit, dx, dy):
        """What dropping a dragged head would do: (steps, displayed pitch, target beat or None, snapped x offset, y offset)."""
        space = self.spaces[page] if page < len(self.spaces) else 18.0
        steps = -int(round(dy / (space / 2.0)))          # up the page = higher pitch
        pcs = self._scale_pcs()
        ladder = [m for m in range(0, 128) if m % 12 in pcs]
        below = [i for i, m in enumerate(ladder) if m <= hit[2]]
        base = below[-1] if below else 0
        idx = max(0, min(len(ladder) - 1, base + steps))
        steps = idx - base                                   # clamped at the ends of the keyboard
        new_pitch = ladder[idx] if steps else hit[2]
        beat, x_off = None, 0.0
        if abs(dx) > space * 0.9:                            # horizontal: snap onto the neighbouring note positions
            cands = [h for h in self.hits[page] if abs(h[1] - hit[1]) < space * 6 and abs(h[0] - (hit[0] + dx)) < space * 3]
            if cands:
                best = min(cands, key=lambda h: abs(h[0] - (hit[0] + dx)))
                beat, x_off = best[3], best[0] - hit[0]
        if abs(dx) > space * 0.9 and beat is None:           # empty space: read the beat from x, between the heads of this system
            row = sorted({(h[0], h[3]) for h in self.hits[page] if abs(h[1] - hit[1]) < space * 16})
            tx = hit[0] + dx
            if len(row) >= 2:
                a, b = row[0], row[-1]
                for lo, hi in zip(row, row[1:]):
                    if lo[0] <= tx <= hi[0]:
                        a, b = lo, hi
                        break
                else:
                    if tx < row[0][0]:
                        a, b = row[0], row[1]
                    else:
                        a, b = row[-2], row[-1]
                if b[0] > a[0] and b[1] != a[1]:
                    raw = a[1] + (tx - a[0]) * (b[1] - a[1]) / (b[0] - a[0])
                    beat = max(0.0, round(raw * 4.0) / 4.0)
                    x_off = dx
        y_off = -steps * space / 2.0
        return steps, new_pitch, beat, x_off, y_off

    def _scale_pcs(self):
        tonic, name = (self.src_key or (0, "C major"))
        minor = "minor" in str(name)
        intervals = (0, 2, 3, 5, 7, 8, 10) if minor else (0, 2, 4, 5, 7, 9, 11)
        chosen = self.key.currentText()
        if chosen not in ("auto", "", None):
            try:
                from music21 import key as _key
                k = _key.Key(chosen)
                tonic, intervals = k.tonic.pitchClass, ((0, 2, 3, 5, 7, 8, 10) if k.mode == "minor" else intervals)
            except Exception:
                pass
        return {(tonic + i + self.transpose.value()) % 12 for i in intervals}

    def preview_pitch(self, pitch, note=None, fallback=False):
        """Sound one pitch on the organ right now (live feedback while a note head is dragged)."""
        if self.chord_hook is None or note is None:
            return
        staves = self.staves_for_export()
        src = pitch - self.hit_params.get("transpose", 0)
        chans = core.stave_go_channels(src, note.ch, staves, note.track, -1, id(note) in core.PEDAL_LEAD_IDS or (id(note) not in {id(x) for x in self.notes} and pitch < 48))
        if not chans and fallback:                       # piano key outside every stave's range: still sound it on the note's own channel
            chans = [note.ch]
        self.chord_hook([(ch, src, max(50, note.vel)) for ch in chans], 0.35)

    def commit_drag(self, page, hit, note, plan):
        steps, new_pitch, beat, _x, _y = plan
        dp = new_pitch - hit[2]
        dt = 0.0
        if beat is not None:
            new_sec = self.barmap.beat_to_sec(self.barmap.sec_to_beat(note.start) + (beat - hit[3]))
            dt = new_sec - note.start
        if dp == 0 and beat is None:
            return
        self.move_selected(dt, dp, note)

    def mark_score(self):
        """Blue rings on the engraved note heads of the selected notes."""
        src_of = {id(n): i for i, n in enumerate(self.notes)}
        wanted = {src_of[i] for i in self.sel_notes if i in src_of}
        transpose = self.hit_params.get("transpose", 0)
        by_pitch = {}
        for q in self.qnotes:
            if q.src in wanted:
                by_pitch.setdefault(q.pitch + transpose, []).append((float(q.start) - 0.05, float(q.end) + 0.05))
        for page, widget in enumerate(self.page_widgets):
            marks = []
            for hit in self.hits[page] if page < len(self.hits) else []:
                if any(lo <= hit[3] < hi for lo, hi in by_pitch.get(hit[2], ())):
                    marks.append((hit[0], hit[1]))
            widget.marks = marks
            widget.update()

    def stretch_selected(self, side, dt, anchor, free=False):
        """Lengthen / shorten the selected notes by dragging their right or left end (snapped to the grid; Alt = free)."""
        notes = self.selected_notes() or [anchor]
        self.push_undo()
        self._free = free
        try:
            if side == "R":
                delta = self.snap_sec(anchor.end + dt) - anchor.end
            else:
                delta = self.snap_sec(anchor.start + dt) - anchor.start
        finally:
            self._free = False
        for n in notes:
            if side == "R":
                n.end = max(n.start + 0.02, n.end + delta)
            else:
                n.start = max(0.0, min(n.end - 0.02, n.start + delta))
        self.after_edit()

    def snap_unit(self):
        """Grid step in beats used for placing / moving notes: the piano roll's own snap, else the score grid."""
        override = getattr(self, "roll_snap", None)
        return float(override) if override else float(core.GRID_CHOICES[self.grid.currentText()])

    def snap_sec(self, t):
        if getattr(self, "_free", False):
            return max(0.0, t)
        if not self.snap.isChecked():
            return max(0.0, t)
        unit = self.snap_unit()
        beat = round(self.barmap.sec_to_beat(max(0.0, t)) / unit) * unit
        return max(0.0, self.barmap.beat_to_sec(beat))

    def move_selected(self, dt, dp, anchor):
        notes = self.selected_notes()
        if not notes:
            self.after_edit()
            return
        self.push_undo()
        delta = self.snap_sec(anchor.start + dt) - anchor.start
        for n in notes:
            length = n.end - n.start
            n.start = max(0.0, n.start + delta)
            n.end = n.start + length
            n.pitch = max(0, min(127, n.pitch + dp))
        self.after_edit()

    def nudge(self, steps, fine=False):
        notes = self.selected_notes()
        if not notes:
            return
        self.push_undo()
        unit = float(core.GRID_CHOICES[self.grid.currentText()])
        for n in notes:
            length = n.end - n.start
            if fine:
                n.start = max(0.0, n.start + steps * 0.01)
            else:
                beat = self.barmap.sec_to_beat(n.start) + steps * unit
                n.start = max(0.0, self.barmap.beat_to_sec(max(0.0, beat)))
            n.end = n.start + length
        self.after_edit()

    def transpose_selected(self, semitones):
        notes = self.selected_notes()
        if notes:
            self.push_undo()
            for n in notes:
                n.pitch = max(0, min(127, n.pitch + semitones))
            self.after_edit()

    def set_stave(self, notes, index):
        self.push_undo()
        for n in notes:
            n.stave = index
        self.after_edit()

    def set_length(self, notes, beats):
        self.push_undo()
        for n in notes:
            b = self.barmap.sec_to_beat(n.start)
            n.end = self.barmap.beat_to_sec(b + beats)
        self.after_edit()

    def set_velocity(self, notes, vel):
        self.push_undo()
        for n in notes:
            n.vel = vel
        self.after_edit()

    def delete_notes(self, notes):
        if notes:
            self.push_undo()
            ids = {id(n) for n in notes}
            self.notes[:] = [n for n in self.notes if id(n) not in ids]
            self.sel_notes = set()
            self.after_edit()

    # ---- piano roll editing (used by the roll window and the shortcuts)
    def describe_at(self, scene_pos, note=None):
        t = scene_pos.x() / self.roll.pps
        pitch = self.roll.top - int(scene_pos.y() // ROW)
        names = ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")
        beat = self.barmap.sec_to_beat(max(0.0, t))
        bar = self.barmap.bar_of_beat(beat)
        in_bar = beat - float(self.barmap.cumulative()[bar]) + 1
        text = f"{names[pitch % 12]}{pitch // 12 - 1}   bar {bar + 1}  beat {in_bar:.2f}"
        if note is not None:
            length = self.barmap.sec_to_beat(note.end) - self.barmap.sec_to_beat(note.start)
            text = (f"{names[note.pitch % 12]}{note.pitch // 12 - 1}   bar {self.barmap.bar_of_beat(self.barmap.sec_to_beat(note.start)) + 1}"
                    f"   length {length:.2f} beats   velocity {note.vel}" + ("   MUTED" if note.mute else ""))
        return text

    def set_mute(self, notes, on):
        if notes:
            self.push_undo()
            for n in notes:
                n.mute = on
            self.after_edit()

    def slice_note(self, note, t):
        t = self.snap_sec(t)
        if not note.start + 0.02 < t < note.end - 0.02:
            return
        self.push_undo()
        tail = core.Note(t, note.end, note.pitch, note.vel, note.ch, note.track, note.stave, note.mute)
        note.end = t
        self.notes.append(tail)
        self.after_edit()

    def copy_notes(self, cut=False):
        notes = self.selected_notes()
        if not notes:
            return
        first = min(n.start for n in notes)
        self.clipboard = [(n.start - first, n.end - first, n.pitch, n.vel, n.ch, n.track, n.stave, n.mute) for n in notes]
        if cut:
            self.delete_notes(notes)
        self.statusBar().showMessage(f"{len(notes)} note(s) {'cut' if cut else 'copied'}", 2500)

    def paste_notes(self):
        clip = getattr(self, "clipboard", None)
        if not clip:
            return
        at = self.snap_sec(getattr(self.roll, "cursor_sec", 0.0))
        if self.selected_bar is not None and self.selected_bar < self.barmap.bar_count and not getattr(self.roll, "cursor_sec", 0.0):
            at = self.barmap.anchors[self.selected_bar]
        self.push_undo()
        fresh = [core.Note(at + a, at + b, *rest) for a, b, *rest in clip]
        self.notes.extend(fresh)
        self.sel_notes = {id(n) for n in fresh}
        self.after_edit()

    def shift_selected(self, steps):
        notes = self.selected_notes()
        if not notes:
            return
        self.push_undo()
        unit = self.snap_unit()
        for n in notes:
            length = n.end - n.start
            beat = self.barmap.sec_to_beat(n.start) + steps * unit
            n.start = max(0.0, self.barmap.beat_to_sec(max(0.0, beat)))
            n.end = n.start + length
        self.after_edit()

    def discard_lengths(self):
        """Every selected note gets one grid step as its length."""
        notes = self.selected_notes()
        if notes:
            self.push_undo()
            self.set_length_beats(notes, self.snap_unit())

    def set_length_beats(self, notes, beats):
        for n in notes:
            n.end = self.barmap.beat_to_sec(self.barmap.sec_to_beat(n.start) + beats)
        self.after_edit()

    def legato_selected(self):
        """Each selected note runs on to the next note start of the selection (last one keeps its length)."""
        notes = sorted(self.selected_notes(), key=lambda n: (n.start, n.pitch))
        if len(notes) < 2:
            return
        self.push_undo()
        starts = sorted({n.start for n in notes})
        for n in notes:
            later = [t for t in starts if t > n.start + 1e-6]
            if later:
                n.end = later[0]
        self.after_edit()

    def quantise_starts(self):
        notes = self.selected_notes()
        if notes:
            self.push_undo()
            for n in notes:
                length = n.end - n.start
                n.start = self.snap_sec(n.start)
                n.end = n.start + length
            self.after_edit()

    def select_all_notes(self, mode="all"):
        sel = self.selected_notes()
        if mode == "all":
            self.sel_notes = {id(n) for n in self.notes}
        elif mode == "none":
            self.sel_notes = set()
        elif mode == "invert":
            self.sel_notes = {id(n) for n in self.notes} - self.sel_notes
        elif mode == "pitch" and sel:
            pitches = {n.pitch for n in sel}
            self.sel_notes = {id(n) for n in self.notes if n.pitch in pitches}
        elif mode == "bar" and self.selected_bar is not None:
            a0, a1 = self.barmap.anchors[self.selected_bar], self.barmap.anchors[self.selected_bar + 1]
            self.sel_notes = {id(n) for n in self.notes if a0 - 1e-6 <= n.start < a1 - 1e-6}
        elif mode == "after" and sel:
            first = min(n.start for n in sel)
            self.sel_notes = {id(n) for n in self.notes if n.start >= first - 1e-6}
        self.roll.apply_selection(self.sel_notes)
        self.refresh_roll(keep_view=True)
        self.mark_score()

    def insert_space(self):
        """Push everything from the selected bar (or the click position) on by one bar and add that bar."""
        bar = self.selected_bar if self.selected_bar is not None else self.barmap.bar_of_beat(self.barmap.sec_to_beat(self.roll.cursor_sec))
        bar = max(0, min(bar, self.barmap.bar_count - 1))
        self.push_undo()
        length = self.barmap.anchors[bar + 1] - self.barmap.anchors[bar]
        at = self.barmap.anchors[bar]
        for n in self.notes:
            if n.start >= at - 1e-6:
                n.start += length
                n.end += length
        anchors = self.barmap.anchors[:bar + 1] + [a + length for a in self.barmap.anchors[bar:]]
        beats = list(self.barmap.beats[:bar + 1]) + list(self.barmap.beats[bar:])
        self.barmap = core.BarMap(anchors, beats)
        self.after_edit()

    def duplicate_notes(self, notes):
        if notes:
            self.push_undo()
            copies = []
            for n in notes:
                c = core.Note(n.start, n.end, n.pitch, n.vel, n.ch, n.track, n.stave, n.mute)
                copies.append(c)
            self.notes.extend(copies)
            self.sel_notes = {id(c) for c in copies}
            self.after_edit()

    def add_note_from_score(self, page, x, y):
        """Add tool: a click on the engraved stave puts a note there - pitch from the line / space, time from the neighbouring notes."""
        if page >= len(self.hits) or not self.hits[page]:
            self.statusBar().showMessage("The score is still being drawn - try again in a moment.")
            return
        space = self.spaces[page] if page < len(self.spaces) else 18.0
        hits = self.hits[page]
        ref = min(hits, key=lambda h: (h[1] - y) ** 2 + ((h[0] - x) * 0.05) ** 2)       # head on the staff you clicked
        if abs(ref[1] - y) > 12 * space:
            return
        pcs = self._scale_pcs()
        ladder = [m for m in range(0, 128) if m % 12 in pcs]
        below = [i for i, m in enumerate(ladder) if m <= ref[2]]
        base = below[-1] if below else 0
        steps = -int(round((y - ref[1]) / (space / 2.0)))
        pitch_shown = ladder[max(0, min(len(ladder) - 1, base + steps))]
        row = sorted((h for h in hits if abs(h[1] - ref[1]) < 14 * space), key=lambda h: h[0])
        left = [h for h in row if h[0] <= x]
        right = [h for h in row if h[0] > x]
        if left and right and right[0][0] > left[-1][0]:
            a, b = left[-1], right[0]
            beat = a[3] + (b[3] - a[3]) * (x - a[0]) / (b[0] - a[0])
        else:
            beat = min(row, key=lambda h: abs(h[0] - x))[3]
        t = self.snap_sec(self.barmap.beat_to_sec(max(0.0, beat)))
        src_note = self._note_of_hit(ref)
        self.push_undo()
        start = t
        beats = dict(self.LENGTHS).get(self.new_len.currentText(), 1.0)
        end = self.barmap.beat_to_sec(self.barmap.sec_to_beat(start) + beats)
        pitch = pitch_shown - self.hit_params.get("transpose", 0)
        n = core.Note(start, end, pitch, 80, src_note.ch if src_note else 0, src_note.track if src_note else 0)
        self.notes.append(n)
        self.sel_notes = {id(n)}
        self.after_edit()
        self.preview_pitch(pitch_shown, n)

    def add_note_at(self, t, pitch, free=False, beats=None):
        if not 0 <= pitch <= 127:
            return
        self.push_undo()
        self._free = bool(free)
        try:
            start = self.snap_sec(t)
        finally:
            self._free = False
        beats = beats or dict(self.LENGTHS).get(self.new_len.currentText(), 1.0)
        end = self.barmap.beat_to_sec(self.barmap.sec_to_beat(start) + beats)
        av = getattr(self, "active_voice", None)           # the active track chosen in the Track / Roll editor
        track, channel = (av[0], av[1]) if av else ((self.notes[-1].track, self.notes[-1].ch) if self.notes else (0, 0))
        n = core.Note(start, end, pitch, 80, channel, track)
        self.notes.append(n)
        self.sel_notes = {id(n)}
        self.after_edit()

    def key_tips(self, modifier):
        """Rows for the key-tips card (key_tips.py): the score keyboard mode keys, when that mode is on."""
        return score_keys.TIPS.get(modifier, []) if self.score_keys.on else []

    def key_tip_badges(self):
        """Letter badges for the tool buttons (their keys are plain shortcuts, so the buttons do not know them)."""
        import importlib
        from PySide6.QtWidgets import QToolBar
        out = []
        tools = getattr(self, "tool_actions", {})
        for kind, _tip, key in importlib.import_module("chrome").TOOLS:
            for bar in self.findChildren(QToolBar):
                widget = bar.widgetForAction(tools[kind]) if kind in tools else None
                if widget is not None:
                    out.append((widget, key))
                    break
        return out

    def key_edit(self, event):
        key, mods = event.key(), event.modifiers()
        shift = bool(mods & Qt.KeyboardModifier.ShiftModifier)
        ctrl = bool(mods & Qt.KeyboardModifier.ControlModifier)
        if key == Qt.Key.Key_Up:
            self.transpose_selected(12 if shift else 1)
        elif key == Qt.Key.Key_Down:
            self.transpose_selected(-12 if shift else -1)
        elif key == Qt.Key.Key_Right:
            self.nudge(1, fine=ctrl)
        elif key == Qt.Key.Key_Left:
            self.nudge(-1, fine=ctrl)
        elif key in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.delete_notes(self.selected_notes())
        elif ctrl and key == Qt.Key.Key_A:
            self.sel_notes = {id(n) for n in self.notes}
            self.roll.apply_selection(self.sel_notes)
        elif ctrl and key == Qt.Key.Key_D:
            self.duplicate_notes(self.selected_notes())
        else:
            return False
        return True

    def note_menu(self, note, pos):
        if id(note) not in self.sel_notes:
            self.select_note(note, False)
        notes = self.selected_notes()
        menu = QMenu(self)
        length = menu.addMenu("Note length / type")
        for label, beats in self.LENGTHS:
            length.addAction(label, lambda b=beats: self.set_length(notes, b))
        loud = menu.addMenu("Velocity (dynamics)")
        for label, vel in (("pp", 30), ("p", 45), ("mp", 60), ("mf", 80), ("f", 100), ("ff", 120)):
            loud.addAction(label, lambda v=vel: self.set_velocity(notes, v))
        fing = menu.addMenu("Fingering")
        for label in ("1", "2", "3", "4", "5", "1-2", "2-3", "3-4", "4-5", "5-4", "4-3", "3-2", "2-1"):
            fing.addAction(label if "-" not in label else f"{label}  (finger change)", lambda l=label: [self.apply_sign(n, "f:" + l) for n in notes])
        fing.addAction("Clear", lambda: [self.apply_sign(n, None) for n in notes])
        mark = menu.addMenu("Pedal mark")
        mark.addAction("Slide (<)", lambda: [self.apply_sign(n, "slide") for n in notes])
        mark.addAction("Toe (^)", lambda: [self.apply_sign(n, "toe") for n in notes])
        mark.addAction("Heel (U)", lambda: [self.apply_sign(n, "heel") for n in notes])
        mark.addAction("None", lambda: [self.apply_sign(n, None) for n in notes])
        on = menu.addMenu("Show on stave (hand crossing)")
        on.addAction("Automatic (by pitch)", lambda: self.set_stave(notes, -1))
        try:
            p = self.params()
            specs = core.make_staves(p["kind"], p["split"], p["split2"], p["split3"], p["pedal"], self.notes,
                                     self.info.get("voice_names"), organ=p.get("organ"))
            for i, spec in enumerate(specs):
                label = p["names"][i] if i < len(p["names"]) and p["names"][i] else spec.name
                on.addAction(label, lambda i=i: self.set_stave(notes, i))
        except Exception:
            pass
        menu.addAction("Octave up", lambda: self.transpose_selected(12))
        menu.addAction("Octave down", lambda: self.transpose_selected(-12))
        menu.addAction("Duplicate (Ctrl+B)", lambda: self.duplicate_notes(notes))
        menu.addAction("Delete (Del)", lambda: self.delete_notes(notes))
        menu.exec(pos)

    # ---- step sequence: play the selected notes again, one chord per step, on the organ
    def _step_groups(self):
        notes = sorted(self.selected_notes(), key=lambda n: (n.start, n.pitch))
        groups, anchor = [], None
        for n in notes:
            if anchor is not None and n.start - anchor <= 0.05:
                groups[-1].append(n)
            else:
                anchor = n.start
                groups.append([n])
        return groups

    def step_play(self, direction=1):
        ids = frozenset(self.sel_notes)
        if ids != self.step_ids:                       # selection changed: start from its first chord
            self.step_groups, self.step_ids, self.step_index = self._step_groups(), ids, 0 if direction > 0 else -1
        if not self.step_groups:
            self.statusBar().showMessage("Select some notes first (click, Shift-click or drag a box).")
            return
        if self.chord_hook is None:
            self.statusBar().showMessage("Open the stave editor from the bridge (Stave editor button) to hear steps on the organ.")
            return
        self.step_index %= len(self.step_groups)
        group = self.step_groups[self.step_index]
        staves = self.staves_for_export()
        items = [(ch, n.pitch, n.vel) for n in group for ch in core.stave_go_channels(n.pitch, n.ch, staves, n.track, -1, id(n) in core.PEDAL_LEAD_IDS)]
        hold = min(3.0, max(0.15, max(n.end - n.start for n in group) * self.barmap.average_bpm()
                             / max(1.0, self.tempo_controller.bpm)))       # note length in seconds at the session tempo
        self.chord_hook(items, hold)
        import time as _t
        self.step_until = _t.time() + hold
        self.roll.set_playhead(group[0].start)
        self.statusBar().showMessage(f"Step {self.step_index + 1} / {len(self.step_groups)}")
        self.step_index = (self.step_index + direction) % len(self.step_groups)

    def hw_step(self, direction):
        """Called from the bridge's engine thread for the KeyLab >> / << buttons: consumed only in step mode."""
        if self.step_mode.isChecked() and self.isVisible():
            self.hwStep.emit(direction)
            return True
        return False

    # ---- fixed transport bar (always on top, whatever the scroll position) + Space = play / stop
    def _build_transport_bar(self):
        from PySide6.QtWidgets import QToolBar
        bar = QToolBar("Transport")
        bar.setObjectName("transportBar")
        bar.setMovable(True)
        bar.setFloatable(True)
        self.transport_bar = bar
        bar.setIconSize(QSize(chrome.STYLE["size"], chrome.STYLE["size"]))
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, bar)
        self.loaded_label = QLabel("  Nothing loaded  ")
        bar.addWidget(self.loaded_label)
        for text, handler, tip in (("New", self.new_blank, "Start a blank score: empty bars to write into (Ctrl+N)"),
                                   ("Track / Roll", self.show_roll, "Open the MIDI Track / Piano Roll Editor (F2)"),
                                   ("+ Bars", self.add_bars, "Add 4 empty bars at the end"),
                                   ("Play", self.play_on_organ, "Play on the organ (Space)"),
                                   ("Stop", self.stop_on_organ, "Stop (Space)"),
                                   ("Play selection", lambda: self.play_on_organ(True), "Play only the selected notes")):
            btn = QPushButton(text)
            btn.setToolTip(tip)
            btn.clicked.connect(lambda _=False, h=handler: h())
            bar.addWidget(btn)
        self.time_slider = polish.make_seek_slider()
        self.time_slider.setMinimumWidth(260)
        self.time_slider.setToolTip("Click or drag to move to a position (plays from there)")
        self.time_slider.seek.connect(self.seek_fraction)
        self.time_slider.moved.connect(lambda v: self._update_timeline(self._fraction_to_file_sec(v), dragging=True))
        bar.addWidget(self.time_slider)
        self.goto_bar = QSpinBox()
        self.goto_bar.setPrefix("Bar ")
        self.goto_bar.setMinimum(1)
        self.goto_bar.setToolTip("Type a bar number and press Enter to go there")
        self.goto_bar.editingFinished.connect(self.go_to_bar)
        bar.addWidget(self.goto_bar)
        self.time_label = QLabel(" 0:00 / 0:00 ")
        bar.addWidget(self.time_label)
        QShortcut(QKeySequence(Qt.Key.Key_Space), self, self.toggle_play)

    # ---- tonic sol-fa
    def key_for_solfa(self):
        """(tonic pitch class as displayed, minor?, text such as 'Eb major')."""
        names = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
        chosen = self.key.currentText()
        if chosen not in ("auto", "", None):
            try:
                from music21 import key as _key
                k = _key.Key(chosen)
                return k.tonic.pitchClass, k.mode == "minor", f"{k.tonic.name.replace('-', 'b')} {k.mode}"
            except Exception:
                pass
        tonic, name = self.src_key or (0, "C major")
        tonic = (tonic + self.transpose.value()) % 12
        minor = "minor" in str(name)
        return tonic, minor, f"{names[tonic]} {'minor' if minor else 'major'}"

    # ---- words (lyrics)
    def lyrics_path(self):
        return (self.path + ".lyrics.json") if getattr(self, "path", None) else None

    def save_lyrics(self):
        """Words are kept in the project file now (the old <file>.lyrics.json is still read when there is no project)."""
        self.project_timer.start(300)

    def load_lyrics(self):
        self.lyrics = {}
        target = self.lyrics_path()
        try:
            if target and os.path.isfile(target):
                with open(target, encoding="utf-8") as handle:
                    self.lyrics = {str(k): list(v) for k, v in json.load(handle).items()}
        except (OSError, ValueError):
            pass

    def open_lyrics(self):
        if not self.notes:
            self.statusBar().showMessage("Open a MIDI file first.")
            return
        LyricsDialog(self).exec()

    def open_solfa(self):
        if not self.qnotes:
            self.statusBar().showMessage("Open a MIDI file first.")
            return
        SolfaDialog(self).exec()

    def apply_theme(self, palette, css):
        chrome.apply_theme(self, palette, css)

    def toggle_play(self):
        focus = QApplication.focusWidget()
        if isinstance(focus, (QLineEdit, QSpinBox, QDoubleSpinBox)) or (isinstance(focus, QComboBox) and focus.isEditable()):
            return
        if self.pos_hook and self.pos_hook() is not None:
            self.pause_on_organ()
        else:
            self.play_on_organ()

    def _file_total_sec(self):
        total = max((n.end for n in self.notes), default=0.0)
        return self.barmap.sec_to_beat(total) * 60.0 / max(1.0, self.barmap.average_bpm()) if total else 0.0

    def _fraction_to_file_sec(self, value):
        return value / 1000.0 * self._file_total_sec()

    def seek_fraction(self, value):
        """Timeline clicked / released: play from that point (or jump there while playing)."""
        t = self._fraction_to_file_sec(value)
        if self.pos_hook and self.pos_hook() is not None and self.seek_hook:
            self.seek_hook(t)
        else:
            self.play_on_organ(offset=t)

    def go_to_bar(self):
        """Move to a bar: shows it in the score (blue), and playback continues from its start."""
        bar = self.goto_bar.value() - 1
        if not self.notes or not 0 <= bar < self.barmap.bar_count:
            return
        self.select_bar(bar)
        t = float(self.barmap.cumulative()[bar]) * 60.0 / max(1.0, self.barmap.average_bpm())
        if self.pos_hook and self.pos_hook() is not None and self.seek_hook:
            self.seek_hook(t)

    def _update_timeline(self, t_file, dragging=False):
        total = max((n.end for n in self.notes), default=0.0)
        file_total = self.barmap.sec_to_beat(total) * 60.0 / max(1.0, self.barmap.average_bpm()) if total else 0.0
        t = t_file or 0.0
        if file_total > 0 and not self.time_slider.dragging:
            self.time_slider.setValue(int(min(1.0, t / file_total) * 1000))
        fmt = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"
        beat = t * self.barmap.average_bpm() / 60.0 if self.notes else 0
        bar = int(self.barmap.bar_of_beat(beat)) + 1 if self.notes else 0
        self.goto_bar.setMaximum(max(1, self.barmap.bar_count if self.notes else 1))
        if t_file is not None and not self.goto_bar.hasFocus():
            self.goto_bar.blockSignals(True)
            self.goto_bar.setValue(max(1, bar))
            self.goto_bar.blockSignals(False)
        self.time_label.setText(f" {fmt(t)} / {fmt(file_total)}  bar {bar}/{self.barmap.bar_count if self.notes else 0} ")

    # ---- playback indicator (fed by the bridge while a file plays)
    def _note_manual_scroll(self, _value):
        if not getattr(self, "_auto_scroll", False):
            self._manual_scroll_until = time.time() + 3.0           # you took the scroll bar: leave it alone for a moment

    def poll_playhead(self):
        t_file = self.pos_hook() if self.pos_hook else None
        now_playing = self.playing()
        if self._was_playing and not now_playing:
            self._was_playing = False
            self._resume_deferred()
        elif now_playing:
            self._was_playing = True
        self._update_timeline(t_file)
        if t_file is not None and t_file == getattr(self, "_last_poll_t", None):
            self._followed = None                                    # playhead standing still (paused): the next move follows again, from any window
        self._last_poll_t = t_file
        if t_file is None:
            self._followed = None                                    # next Play follows from its first bar
            if self.roll.play_time is not None and time.time() > self.step_until:
                self.roll.set_playhead(None)
                self.highlight_bar(None)
            return
        if self.raw_playing_hook is not None and self.raw_playing_hook():
            sec = t_file                                              # the take itself is playing (not the roll's preview): file time IS the roll's time
            beat = self.barmap.sec_to_beat(sec)
        else:
            beat = t_file * self.barmap.average_bpm() / 60.0      # the preview is written at the average tempo (file time, whatever the playback BPM)
            sec = self.barmap.beat_to_sec(beat)
        self.roll.set_playhead(sec)
        bar = min(self.barmap.bar_count - 1, max(0, int(self.barmap.bar_of_beat(beat))))
        self.highlight_bar(bar)
        if bar != getattr(self, "_followed", None):                 # the score follows the music
            self._followed = bar
            self._manual_scroll_until = 0.0                          # a new bar always follows, even just after you scrolled
            self.scroll_to_bar(bar)
        elif time.time() >= getattr(self, "_manual_scroll_until", 0.0):
            self.scroll_to_bar(bar)                                  # still on this bar: keep it in view (page re-laid out, window resized...)

    def bar_y(self, bar):
        """(page index, y in that page widget's pixels) of a bar in the engraved score, from where its note heads sit."""
        if not self.hits or not self.page_dims:
            return None
        cum = self.barmap.cumulative()
        for reach in range(0, self.barmap.bar_count):
            for b in {bar - reach, bar + reach}:
                if not 0 <= b < self.barmap.bar_count:
                    continue
                lo, hi = float(cum[b]) - 0.01, float(cum[b + 1]) - 0.01
                for page, hits in enumerate(self.hits):
                    ys = [h[1] for h in hits if lo <= h[3] < hi]
                    if ys and page < len(self.page_widgets):
                        vh = self.page_dims[page][1]
                        return page, min(ys) / vh * self.page_widgets[page].height()
        return None

    def scroll_to_bar(self, bar, always=False):
        """Scroll the engraved score (down the page, on to the next page) so this bar stays in view."""
        where = self.bar_y(bar)
        if where is None:
            return
        page, y = where
        y += self.page_widgets[page].y()
        sb = self.preview.verticalScrollBar()
        view = self.preview.viewport().height()
        if always or not (sb.value() + view * 0.08 < y < sb.value() + view * 0.62):
            self._auto_scroll = True
            try:
                sb.setValue(int(max(0, y - view * 0.25)))
            finally:
                self._auto_scroll = False

    def highlight_bar(self, bar, colour="#e02020"):
        """Colour the current bar in the engraved score (red = playing, blue = selected; only changed pages reload)."""
        if (bar, colour) == (self.hl_bar, getattr(self, "hl_col", None)) or not self.pages or len(self.page_widgets) != len(self.pages):
            return
        old, self.hl_bar, self.hl_col = self.hl_bar, bar, colour
        counts = [svg.count('class="measure"') for svg in self.pages]
        def locate(b):
            if b is None:
                return None
            for pi, c in enumerate(counts):
                if b < c:
                    return pi, b
                b -= c
            return None
        for loc in {locate(old), locate(bar)} - {None}:
            page = loc[0]
            svg = self.pages[page]
            if locate(bar) is not None and locate(bar)[0] == page:
                svg = render.highlight_measure(svg, locate(bar)[1], colour)
            self.page_widgets[page].load(QByteArray(svg.encode("utf-8")))

    def save_edited_midi(self):
        """Write the (edited) notes as played - real timing, original tracks' channels - to a new MIDI file."""
        if not self.notes:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Save edited MIDI", self._suggest(" (edited).mid"), "MIDI (*.mid *.midi *.kar)")
        if not path:
            return
        import mido
        events = []
        for n in self.notes:
            events.append((int(round(self.barmap.sec_to_beat(n.start) * 480)), 1, n.pitch, n.vel, n.ch))
            events.append((int(round(self.barmap.sec_to_beat(n.end) * 480)), 0, n.pitch, 0, n.ch))
        events.sort(key=lambda e: (e[0], e[1]))
        track = mido.MidiTrack([mido.MetaMessage("set_tempo", tempo=int(60_000_000 / self.tempo_controller.bpm), time=0)])
        for text_beat, text in self.setter_markers():
            events.append((int(round(text_beat * 480)), -1, 0, 0, text))
        events.sort(key=lambda e: (e[0], e[1]))
        prev = 0
        for tick, kind, pitch, vel, ch in events:
            if kind == -1:
                track.append(mido.MetaMessage("marker", text=ch, time=tick - prev))
            else:
                track.append(mido.Message("note_on" if kind else "note_off", channel=ch, note=pitch, velocity=vel, time=tick - prev))
            prev = tick
        mid = mido.MidiFile(type=0, ticks_per_beat=480)
        mid.tracks.append(track)
        mid.save(path)
        self.unsaved = False
        self.statusBar().showMessage(f"Saved {path}")
        return True

    def voice_colours(self):
        """(track, channel) -> a colour of its own, stable while the file's tracks stay the same."""
        keys = sorted({(n.track, n.ch) for n in self.notes} | set(getattr(self, "extra_voices", ())))
        return {k: QColor.fromHsv((i * 137 + 20) % 360, 175, 255) for i, k in enumerate(keys)}

    def open_shape(self):
        import quant_tools
        if getattr(self, "_shape_dialog", None) is None or not self._shape_dialog.isVisible():
            self._shape_dialog = quant_tools.ShapeDialog(self)
        self._shape_dialog.show()
        self._shape_dialog.raise_()

    def refresh_roll(self, keep_view=False):
        if self.playing():
            self._held_roll = True
            return
        bar = self.roll.horizontalScrollBar()
        value = bar.value()
        ghosts = []
        for q in (self.qnotes if (self.roll.show_ghosts or self.roll.only_quantised) else []):
            ghosts.append((self.barmap.beat_to_sec(float(q.start)), self.barmap.beat_to_sec(float(q.end)), q.pitch, q.track, q.ch))
        self.roll.populate(self.notes, self.barmap, ghosts, self.selected_bar, self.sel_notes)
        if self.roll_window is not None:
            self.keys.update()
            self.velocity_lane.update()
            tracks = getattr(self.roll_window, "tracks", None)
            if tracks is not None:
                tracks.refresh()
        if keep_view:
            bar.setValue(value)

    def params(self):
        kind = self.kind()
        return {
            "kind": kind, "split": self.split.value(), "split2": self.split2.value(), "split3": self.split3.value(),
            "pedal": self.pedal.value(), "organ": self.organ_params(),
            "grid": Fraction(1, 8) if self.source.currentIndex() == 1 else core.GRID_CHOICES[self.grid.currentText()],
            "triplets": self.triplets.isChecked(),
            "legato": Fraction(0) if self.source.currentIndex() == 1 else Fraction(self.legato.value()).limit_denominator(8),
            "chord": (0.02 if self.source.currentIndex() == 1 else self.chord.value() / 1000.0), "key": self.key.currentText(), "dynamics": self.dynamics.isChecked(),
            "dyn_bias": self.dyn_bias.value(), "title": self.title.text(), "composer": self.composer.text(),
            "page": self.page.currentText(), "scale": self.scale.value(),
            "bar_grid": dict(self.bar_grid), "meter": self.meter.currentText(),
            "tempo_bpm": self.tempo_controller.bpm,
            "transpose": self.transpose.value(), "names": [s.strip() for s in self.stave_names.text().split(",")],
            "slurs": self.slurs.isChecked(), "staccato": self.staccato.isChecked(),
            "final_bar": self.final_bar.isChecked(), "probe": self.need_probe,
            "setters": {x["bar"]: self.setter_label(x) for x in self.setters},
            "hidden": sorted(self.hidden_tracks), "hold": self.hold.value(), "signs": self.sign_params(), "lyrics": dict(getattr(self, "lyrics", {})),
            "spacing": {"spacingStaff": self.sp_staff.value(), "spacingBraceGroup": self.sp_group.value(), "spacingBracketGroup": self.sp_group.value(),
                    "spacingSystem": self.sp_system.value(), "spacingLinear": self.sp_note.value()},
            "adv": {"solfa_doh": getattr(self, "solfa_doh", None), "max_voices": self.adv_nvoices.value(), "divisions": dict(self.divisions), "arranger": self.arranger.text(), "voices": self.adv_voices.isChecked(), "tidy_rests": self.adv_tidy.isChecked(), "fast": self.adv_fast.isChecked(), "multirest": self.adv_multirest_n.value() if self.adv_multirest.isChecked() else 0,
                    "clef_switch": self.adv_clef.isChecked(), "rehearsal": self.adv_rehearsal.isChecked()},
        }

    def playing(self):
        """True while a take / preview is playing (not paused): background work waits for it to stop."""
        try:
            pos_hook = getattr(self, "pos_hook", None)
            if pos_hook is None or pos_hook() is None:
                return False
            paused_hook = getattr(self, "paused_hook", None)
            return not (paused_hook is not None and paused_hook())
        except Exception:
            return False

    def _resume_deferred(self):
        """Run the work held back during playback (one engrave / one roll refresh / one autosave)."""
        if self._held_change:
            self._held_change = None
            self.changed()
        if self._held_roll:
            self._held_roll = False
            self.refresh_roll(keep_view=True)

    def keys_active(self):
        return self.key_editor.on or self.score_keys.on

    def engrave_chip(self):
        """The score's state for the keyboard-mode status bars: engraving takes seconds, the roll and the bar answer at once."""
        if self.job_running or self.timer.isActive():
            return "<span style='color:#ff8a3d'>score updating...</span>"
        return "<span style='color:#6fcf97'>score up to date</span>"

    def refresh_key_bars(self):
        for editor in (self.key_editor, self.score_keys):
            if editor.on:
                editor.hud_update()

    def changed(self, *_, delay=250):
        if not self.notes:
            return
        if not self._restoring:
            self.unsaved = True
        if self.playing():
            self._held_change = delay if isinstance(delay, int) else 250
            return
        delay = delay if isinstance(delay, int) else 250
        typing = self.keys_active()
        if typing:
            try:
                quiet = max(150, min(3000, int(str(self.settings.value("key_engrave_ms", 400)))))
            except ValueError:
                quiet = 400
            delay = max(delay, quiet)                       # keyboard editing: engrave once, when the keys pause (not after every key)
        self.timer.start(delay)
        if self.project_path and not self._restoring:
            self.project_timer.start(8000 if typing else 1500)       # autosave the project a moment after the last change
        QTimer.singleShot(0, self.refresh_key_bars)

    def rebuild(self):
        if not self.notes:
            return
        self.generation += 1
        self.statusBar().showMessage("Quantising...")
        if self.job_running:
            self.job_dirty = True                          # one engraving at a time; the newest request runs next
            return
        self.start_job()

    def prewarm_engraver(self):
        """Start the engraving process now and let it import music21 and engrave one note, so the first real job is quick.
        Harmless when called again, and a failure leaves the normal path (process or thread on the first job) untouched."""
        if self.pool is not None:
            return
        try:
            import concurrent.futures, multiprocessing
            import engrave_job
            self.pool = concurrent.futures.ProcessPoolExecutor(max_workers=1, mp_context=multiprocessing.get_context("spawn"))
            self.pool.submit(engrave_job.warm_up)
        except Exception as exc:
            print("Engraver warm-up skipped:", exc)
            self.pool = None

    def start_job(self):
        generation = self.generation
        self.job_dirty = False
        QTimer.singleShot(0, self.refresh_key_bars)
        params = self.params()
        barmap = core.BarMap(list(self.barmap.anchors), list(self.barmap.beats))
        notes = list(self.notes)
        self.job_ids = {id(n) for n in notes}
        self.job_running = True
        names = self.info.get("voice_names")
        if self.pool is not False:
            try:
                if self.pool is None:
                    import concurrent.futures, multiprocessing
                    self.pool = concurrent.futures.ProcessPoolExecutor(max_workers=1,
                                                                       mp_context=multiprocessing.get_context("spawn"))
                import engrave_job
                future = self.pool.submit(engrave_job.run, params, notes, list(barmap.anchors), list(barmap.beats), names,
                                          PAGE_SIZES[params["page"]][:2])
                future.add_done_callback(lambda f, g=generation: self._job_done(g, f))
                return
            except Exception as exc:                       # no process pool here: fall back to a thread
                print("Engraving in a separate process failed, using a thread:", exc)
                self.pool = False
        threading.Thread(target=self._work, args=(generation, params, notes, barmap), daemon=True).start()

    def _job_done(self, generation, future):
        try:
            result = future.result()
        except Exception as exc:                           # the child died: switch to threads for the rest of the session
            self.pool = False
            result = {"error": f"engraving process failed ({exc})", "trace": ""}
        self.result_ready.emit(generation, result)

    def _work(self, generation, p, notes, barmap):
        with self.lock:
            try:
                q = core.quantise(notes, barmap, p["grid"], p["triplets"], p["chord"], legato_gap=p["legato"],
                                  bar_grid=p["bar_grid"])
                core.STAVE_HOLD = float(p.get("hold", 0.0))
                hidden = {tuple(h) for h in p.get("hidden", [])}
                if hidden:
                    q = [x for x in q if (x.track, x.ch) not in hidden]
                    notes = [n for n in notes if (n.track, n.ch) not in hidden]
                src_key = None
                if p["probe"]:
                    k = render.detect_key(q)
                    src_key = (k.tonic.pitchClass, f"{k.tonic.name.replace('-', 'b')} {k.mode}")
                staves = core.make_staves(p["kind"], p["split"], p["split2"], p["split3"], p["pedal"], notes,
                                          self.info.get("voice_names"), organ=p.get("organ"))
                label = p["meter"] if p["meter"] in ("6/8", "12/8", "3/8", "2/2") else None
                score = render.build_score(q, barmap, staves, p["key"], p["title"], p["composer"], p["dynamics"],
                                           p["dyn_bias"], p["legato"], p["tempo_bpm"],
                                           {0: label} if label else None, p["transpose"], p["names"], p["slurs"],
                                           p["staccato"], p["final_bar"], p["setters"], p.get("signs"), p.get("adv"), p.get("lyrics"))
                xml = render.musicxml(score)
                width, height, _ = PAGE_SIZES[p["page"]]
                pages = render.svg_pages(xml, width, height, p["scale"], spacing=p.get("spacing"))
                hits, dims, spaces = render.collect_hits(float(int(round(p["tempo_bpm"]))) if p.get("tempo_bpm") else 120.0)
                result = {"q": q, "xml": xml, "pages": pages, "p": p, "src_key": src_key, "hits": hits, "dims": dims,
                          "spaces": spaces}
            except Exception as exc:
                import traceback
                result = {"error": f"{exc}", "trace": traceback.format_exc()}
        self.result_ready.emit(generation, result)

    def _on_result(self, generation, result):
        self.job_running = False
        QTimer.singleShot(0, self.refresh_key_bars)
        ids = getattr(self, "job_ids", None)
        if self.job_dirty:
            self.start_job()                               # edits arrived while engraving: go again with the newest state
        if generation != self.generation:
            return
        if "error" not in result:
            self.shown_ids = ids
        if "error" in result:
            self.statusBar().showMessage("Could not engrave: " + result["error"])
            print(result["trace"])
            return
        self.qnotes, self.xml, self.pages = result["q"], result["xml"], result["pages"]
        self.hits, self.page_dims = result.get("hits", []), result.get("dims", [])
        self.spaces = result.get("spaces", [])
        self.hit_params = result["p"]
        if result.get("src_key"):
            self.src_key = result["src_key"]
            self.need_probe = False
            self.src_key_label.setText(f"Detected key: {self.src_key[1]}")
        self.page_ratio = PAGE_SIZES[result["p"]["page"]][1] / PAGE_SIZES[result["p"]["page"]][0]
        self.refresh_roll(keep_view=True)
        self.show_pages()
        if self.selected_bar is not None and self.selected_bar < self.barmap.bar_count:
            self.hl_bar = None
            self.highlight_bar(self.selected_bar, "#2a6df0")           # the selected bar stays marked after a redraw
        if getattr(self, "_to_top", False):                   # a newly loaded file starts at the top of its score
            self._to_top = False
            QTimer.singleShot(0, lambda: self.preview.verticalScrollBar().setValue(0))
        self.statusBar().showMessage(f"{self.barmap.bar_count} bars, {len(self.pages)} page(s), "
                                     f"{self.barmap.average_bpm():.0f} BPM average")
        try:                                                   # playing: carry on from the same place with the updated score
            now = self.pos_hook() if self.pos_hook else None
            paused = bool(self.paused_hook()) if self.paused_hook else False
            if now is not None and not paused and not self.job_dirty and not getattr(self, "_to_top", False):
                self.play_on_organ(offset=float(now))
        except Exception:
            pass

    def show_pages(self):
        scroll = self.preview.verticalScrollBar().value()
        while self.preview_layout.count():
            item = self.preview_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        width = max(400, self.preview.viewport().width() - 40)
        widgets = []
        for svg in self.pages:
            widget = ScorePage(self, len(widgets))
            widget.setCursor(self.roll.viewport().cursor())
            widget.load(QByteArray(svg.encode("utf-8")))
            widget.setFixedSize(width, int(width * self.page_ratio))
            widget.setStyleSheet("background: white;")
            self.preview_layout.addWidget(widget)
            widgets.append(widget)
        self.page_widgets, self.hl_bar = widgets, None
        try:
            self.stave_bands = [render.staff_bands(svg) for svg in self.pages]
        except Exception:
            self.stave_bands = []
        self.mark_score()
        self.preview.verticalScrollBar().setValue(scroll)
        self.score_keys.regain_focus()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.pages:
            QTimer.singleShot(150, self.show_pages)

    # ---- export
    def _suggest(self, extension):
        folder = SHEET_FOLDER if os.path.isdir(SHEET_FOLDER) else os.path.expanduser("~")
        return os.path.join(folder, (self.title.text() or "score") + extension)

    def export_pdf(self):
        if not self.pages:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export PDF", self._suggest(".pdf"), "PDF (*.pdf)")
        if path:
            self.write_pdf(path)

    def write_pdf(self, path):
        _, _, size_id = PAGE_SIZES[self.page.currentText()]
        writer = QPdfWriter(path)
        writer.setPageSize(QPageSize(size_id))
        writer.setResolution(300)
        writer.setTitle(self.title.text())
        painter = QPainter(writer)
        for i, svg in enumerate(self.pages):
            if i:
                writer.newPage()
            renderer = QSvgRenderer(QByteArray(svg.encode("utf-8")))
            area = writer.pageLayout().paintRectPixels(writer.resolution())
            renderer.render(painter, QRectF(0, 0, area.width(), area.height()))
        painter.end()
        self.statusBar().showMessage(f"Saved {path}")

    def export_xml(self):
        if not self.xml:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export MusicXML", self._suggest(".musicxml"), "MusicXML (*.musicxml *.xml *.mxl)")
        if path:
            if path.lower().endswith(".mxl"):
                import zipfile
                container = ('<?xml version="1.0" encoding="UTF-8"?>'
                             '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
                             '<rootfiles><rootfile full-path="score.musicxml" '
                             'media-type="application/vnd.recordare.musicxml+xml"/></rootfiles></container>')
                with zipfile.ZipFile(path, "w") as archive:
                    archive.writestr("mimetype", "application/vnd.recordare.musicxml", compress_type=zipfile.ZIP_STORED)
                    archive.writestr("META-INF/container.xml", container)
                    archive.writestr("score.musicxml", self.xml)
            else:
                with open(path, "w", encoding="utf-8") as stream:
                    stream.write(self.xml)
            self.statusBar().showMessage(f"Saved {path}")

    def export_midi(self):
        if not self.notes:
            return
        path, _ = QFileDialog.getSaveFileName(self, "Export straightened MIDI", self._suggest(" (straight).mid"), "MIDI (*.mid *.midi *.kar)")
        if not path:
            return
        box = QMessageBox(self)
        box.setText("Write the notes exactly on the quantised grid, or keep your own feel inside the straightened bars?")
        grid_btn = box.addButton("On the grid", QMessageBox.ButtonRole.AcceptRole)
        box.addButton("Keep my feel", QMessageBox.ButtonRole.RejectRole)
        box.exec()
        core.export_fixed_midi(self.notes, self.barmap, path, bpm=self.tempo_controller.bpm,
                               quantised=self.qnotes if box.clickedButton() is grid_btn else None,
                               staves=self.staves_for_export(), markers=self.setter_markers() + self.voice_markers())
        self.statusBar().showMessage(f"Saved {path}")

    def closeEvent(self, event):
        if not self.confirm_discard():
            event.ignore()
            return
        self.flush_project()
        if self.pool:
            self.pool.shutdown(wait=False, cancel_futures=True)
        self.settings.setValue("geometry", self.saveGeometry())
        self.settings.setValue("window_state", self.saveState())
        self.settings.setValue("splitters", self.splitter.saveState())
        self.settings.setValue("body", self.body.saveState())
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    import copyright_notice
    if not copyright_notice.require_agreement():
        sys.exit(0)
    render.init_verovio()
    window = Stave()
    window.show()
    if len(sys.argv) > 1 and os.path.isfile(sys.argv[1]):
        window.load(sys.argv[1])
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
