"""Sol-fa entry: type tonic sol-fa voices (S A T B) bar by bar under a picture of the notes already in the score, hear each note as it is
typed, and turn them into real MIDI notes (new tracks) that show up in the Stave Station and the Piano Roll.

Notation of a cell (one bar of one voice), tokens separated by spaces:
  syllable   d r m f s l t, chromatic de ma fe lo ta   (doh = the key note chosen above)
  octave     d'  d''  one / two octaves up,  d,  d,,  down   (octave 0 = the doh nearest middle C)
  length     a number after the token: 1 whole, 2 half, 4 quarter, 8 eighth, 16 ..., 3 / 6 / 12 = triplet halves / quarters / eighths;
             a dot after it lengthens by half (4. = dotted quarter). A token without a number keeps the previous length.
  z          rest (z4 = a quarter rest);   -  holds the previous note for one more previous-length.
Example  d'4 r'8 m'8 f'2 .   a bar of 4 beats: quarter, two eighths, half.

CHANGELOG
2026-11-29  Doh defaults to the file's own key (MIDI key signature, else the key found for the score); the doh chosen here is also what the sol-fa staves print (v2.0.9-93).
2026-11-29  Apply binds the sol-fa staves of the current custom layout to the entered voices (they printed on the organ staves before); Doh starts from the detected key when the key box is "auto" (v2.0.9-92).
2026-11-29  New (v2.0.9-91).
"""
import re
from fractions import Fraction

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPen
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QScrollArea,
                               QSpinBox, QVBoxLayout, QWidget)

import core
import solfa

SYL_INDEX = {name: i for i, name in enumerate(solfa.SYL)}
TOKEN = re.compile(r"^(z|-|d|de|r|ma|m|f|fe|s|lo|l|ta|t)((?:'+|,+)?)(\d+)?(\.?)$")
VOICES = ("Soprano", "Alto", "Tenor", "Bass")
COL_W = 170
LABEL_W = 70
PITCH_NAMES = ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")


_PC = {"C": 0, "C#": 1, "Db": 1, "D": 2, "D#": 3, "Eb": 3, "E": 4, "F": 5, "F#": 6, "Gb": 6, "G": 7, "G#": 8, "Ab": 8, "A": 9,
       "A#": 10, "Bb": 10, "B": 11, "Cb": 11}


def midi_key(path):
    """(tonic pitch class, is minor) from the first key-signature event of a MIDI file, or None."""
    try:
        if not path or not str(path).lower().endswith((".mid", ".midi", ".kar")):
            return None
        import mido
        for track in mido.MidiFile(path).tracks:
            for msg in track:
                if msg.type == "key_signature":
                    name = str(msg.key)
                    minor = name.endswith("m")
                    pc = _PC.get(name[:-1] if minor else name)
                    return (pc, minor) if pc is not None else None
    except Exception:
        return None
    return None


def parse_cell(text, doh_pc, default_beats=Fraction(1)):
    """-> (events, last_default, error). events = [(offset in beats, length in beats, midi or None)]; None = rest. error = text of the bad token."""
    ref = solfa._doh_near_middle(doh_pc)
    events, pos, last_note, cur = [], Fraction(0), None, Fraction(default_beats)
    for raw in text.replace("|", " ").split():
        m = TOKEN.match(raw)
        if not m:
            return events, cur, raw
        name, marks, number, dot = m.groups()
        if number:
            n = int(number)
            if n <= 0:
                return events, cur, raw
            cur = Fraction(4, n)
        length = cur * Fraction(3, 2) if dot else cur
        if name == "-":
            if last_note is None:
                return events, cur, raw
            off, ln, midi = events[last_note]
            events[last_note] = (off, ln + length, midi)
        elif name == "z":
            events.append((pos, length, None))
            last_note = None
        else:
            midi = ref + SYL_INDEX[name] + 12 * (marks.count("'") - marks.count(","))        # ref = the doh nearest middle C (octave 0)
            events.append((pos, length, midi))
            last_note = len(events) - 1
        pos += length
    return events, cur, None


def cell_beats(text, doh_pc, default_beats=Fraction(1)):
    events, cur, error = parse_cell(text, doh_pc, default_beats)
    return (sum((ln for _o, ln, _m in events), Fraction(0)) if events else Fraction(0)), cur, error


class RefStrip(QWidget):
    """The notes already in the score, drawn per bar above the sol-fa cells (same bar columns), with a bar number on each."""

    def __init__(self, stave):
        super().__init__()
        self.stave = stave
        self.setFixedHeight(84)
        bars = stave.barmap.bar_count
        self.setFixedWidth(COL_W * bars)
        self.hidden_voices = set()

    def paintEvent(self, _event):
        st, p = self.stave, QPainter(self)
        p.fillRect(self.rect(), QColor(24, 28, 34))
        cum = st.barmap.cumulative()
        notes = [n for n in st.notes if (n.track, n.ch) not in self.hidden_voices]
        if not notes:
            return
        lo, hi = min(n.pitch for n in notes), max(n.pitch for n in notes)
        span = max(12, hi - lo + 1)
        for bar in range(st.barmap.bar_count):
            x0 = bar * COL_W
            p.setPen(QPen(QColor(90, 100, 115), 1))
            p.drawLine(x0, 0, x0, self.height())
            p.setPen(QColor(160, 170, 185))
            p.drawText(QPointF(x0 + 4, 12), str(bar + 1))
        for n in notes:
            b0, b1 = float(st.barmap.sec_to_beat(n.start)), float(st.barmap.sec_to_beat(n.end))
            bar = max(0, min(st.barmap.bar_count - 1, st.barmap.bar_of_beat(b0)))
            length = float(cum[bar + 1] - cum[bar]) or 1.0
            x = bar * COL_W + (b0 - float(cum[bar])) / length * COL_W
            w = max(2.0, (b1 - b0) / length * COL_W)
            y = 16 + (hi - n.pitch) / span * (self.height() - 22)
            p.fillRect(QRectF(x, y, w, 3), QBrush(QColor.fromHsv((n.ch * 47 + n.track * 91) % 360, 170, 240)))
        p.end()


class SolfaEntry(QDialog):
    """Grid: rows S A T B, one cell per bar. Typing a space after a note plays it."""

    def __init__(self, stave):
        super().__init__(stave)
        self.stave = stave
        self.setWindowTitle("Sol-fa entry")
        self.setModal(False)
        bars = max(1, stave.barmap.bar_count)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(6, 6, 6, 6)
        outer.setSpacing(4)
        top = QHBoxLayout()
        top.addWidget(QLabel("Doh ="))
        self.doh = QComboBox()
        self.doh.addItems(PITCH_NAMES)
        self.doh.setCurrentIndex(self._guess_doh())
        self.doh.currentIndexChanged.connect(self.recheck)
        top.addWidget(self.doh)
        self.minor = QCheckBox("minor key (lah-based)")
        self.minor.setToolTip("Doh is then the relative major; this only changes the suggested doh when you change the key box.")
        top.addWidget(self.minor)
        self.hear = QCheckBox("Hear notes as I type")
        self.hear.setChecked(True)
        top.addWidget(self.hear)
        top.addStretch()
        top.addWidget(QLabel("Cell syntax: d r m f s l t - ' up  , down - number = length (4 quarter, 8 eighth, 3/6/12 triplets, 4. dotted) - z rest - - hold"))
        outer.addLayout(top)
        self.status = QLabel("")
        scroll = QScrollArea()
        scroll.setWidgetResizable(False)
        body = QWidget()
        grid = QGridLayout(body)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(1)
        self.strip = RefStrip(stave)
        grid.addWidget(QLabel("Score"), 0, 0)
        grid.addWidget(self.strip, 0, 1, 1, bars)
        self.cells, self.chan, self.track = [], [], []
        used_tracks = [n.track for n in stave.notes] or [0]
        first_ch = stave.notes[0].ch if stave.notes else 0
        earlier = getattr(stave, "solfa_assign", None) if getattr(stave, "solfa_for", None) == stave.path else None
        for v, name in enumerate(VOICES):
            row = []
            label = QWidget()
            lay = QVBoxLayout(label)
            lay.setContentsMargins(2, 0, 2, 0)
            lay.addWidget(QLabel(name))
            ch = QSpinBox()
            ch.setRange(1, 16)
            ch.setValue((earlier[v][1] if earlier else first_ch) + 1)
            ch.setPrefix("ch ")
            ch.setToolTip("MIDI channel the voice is written on (the organ manual it plays).")
            lay.addWidget(ch)
            self.chan.append(ch)
            self.track.append(earlier[v][0] if earlier else max(used_tracks) + 1 + v)
            label.setFixedWidth(LABEL_W + 30)
            grid.addWidget(label, v + 1, 0)
            for b in range(bars):
                cell = QLineEdit()
                cell.setFixedWidth(COL_W - 1)
                cell.setPlaceholderText(f"bar {b + 1}")
                cell.textEdited.connect(lambda text, vv=v, bb=b: self.edited(vv, bb, text))
                grid.addWidget(cell, v + 1, b + 1)
                row.append(cell)
            self.cells.append(row)
        scroll.setWidget(body)
        outer.addWidget(scroll, 1)
        outer.addWidget(self.status)
        bottom = QHBoxLayout()
        apply_ = QPushButton("Apply to the score")
        apply_.setToolTip("Writes the typed voices as notes on new tracks (replacing what an earlier Apply wrote).")
        apply_.clicked.connect(self.apply)
        close = QPushButton("Close")
        close.clicked.connect(self.close)
        bottom.addStretch()
        bottom.addWidget(apply_)
        bottom.addWidget(close)
        outer.addLayout(bottom)
        self.resize(1000, 380)
        self.restore_text()

    # ---- helpers
    def _guess_doh(self):
        """Doh of the file's own key: an earlier choice for this file, the MIDI key signature, the key found for the score, the
        key box, else detected from the notes (organ / piano). Minor keys give their relative major (lah-based)."""
        st = self.stave
        if getattr(st, "solfa_for", None) == st.path and getattr(st, "solfa_doh", None) is not None:
            return int(st.solfa_doh)
        sig = midi_key(st.path)
        if sig is not None:
            return solfa.doh_for(sig[0], sig[1])
        found = getattr(st, "src_key", None)
        if found:
            return solfa.doh_for(int(found[0]), "minor" in str(found[1]))
        names = {n: i for i, n in enumerate(PITCH_NAMES)}
        key = st.key.currentText()
        if key and key.lower() != "auto":
            return names.get(key.split()[0].replace("-", "b").capitalize(), 0)
        try:
            import render
            detected = render.detect_key(st.qnotes) if st.qnotes else None
            if detected is not None:
                return solfa.doh_for(detected.tonic.pitchClass, detected.mode == "minor")
        except Exception:
            pass
        return 0

    def doh_pc(self):
        return self.doh.currentIndex()

    def bar_beats(self, bar):
        cum = self.stave.barmap.cumulative()
        return cum[bar + 1] - cum[bar]

    def default_before(self, voice, bar):
        """The length a cell starts with: the one the previous non-empty cell of the voice ended on (quarter at the start)."""
        cur = Fraction(1)
        for b in range(bar):
            text = self.cells[voice][b].text()
            if text.strip():
                _beats, cur, _err = cell_beats(text, self.doh_pc(), cur)
        return cur

    def edited(self, voice, bar, text):
        if self.hear.isChecked() and text.endswith(" "):
            events, _cur, error = parse_cell(text, self.doh_pc(), self.default_before(voice, bar))
            if error is None and events and events[-1][2] is not None:
                self.stave.audition(events[-1][2])
        self.recheck()

    def recheck(self, *_):
        problems = 0
        for v, row in enumerate(self.cells):
            cur = Fraction(1)
            for b, cell in enumerate(row):
                text = cell.text()
                if not text.strip():
                    cell.setStyleSheet("")
                    continue
                beats, cur, error = cell_beats(text, self.doh_pc(), cur)
                full = self.bar_beats(b)
                if error is not None:
                    colour, tip = "#d04040", f"Not understood: {error}"
                elif beats == full:
                    colour, tip = "#3a9a5a", f"{float(beats):g} of {float(full):g} beats"
                else:
                    colour, tip = "#d0a030", f"{float(beats):g} of {float(full):g} beats"
                    problems += 1 if beats > full else 0
                cell.setStyleSheet(f"QLineEdit {{ border: 2px solid {colour}; }}")
                cell.setToolTip(tip)
        self.status.setText("Green = the bar is full; amber = short or over; red = a token is not understood.")

    # ---- results
    def voice_notes(self, voice):
        """[(start beat, end beat, midi)] of one voice, or raises ValueError(text) on a bad token."""
        cum = self.stave.barmap.cumulative()
        out, cur = [], Fraction(1)
        for b, cell in enumerate(self.cells[voice]):
            text = cell.text()
            if not text.strip():
                continue
            events, cur, error = parse_cell(text, self.doh_pc(), cur)
            if error is not None:
                raise ValueError(f"{VOICES[voice]}, bar {b + 1}: {error}")
            for off, ln, midi in events:
                if midi is not None:
                    out.append((cum[b] + off, cum[b] + off + ln, midi))
        return out

    def apply(self):
        st = self.stave
        try:
            per_voice = [self.voice_notes(v) for v in range(len(VOICES))]
        except ValueError as exc:
            self.status.setText(f"Not applied - {exc}")
            return
        st.push_undo()
        mine = {(self.track[v], self.chan[v].value() - 1) for v in range(len(VOICES))} | set(getattr(st, "solfa_voices", set()))
        st.notes[:] = [n for n in st.notes if (n.track, n.ch) not in mine]
        names = st.info.setdefault("voice_names", {})
        keep = set()
        for v, notes in enumerate(per_voice):
            key = (self.track[v], self.chan[v].value() - 1)
            if not notes:
                continue
            keep.add(key)
            names[key] = VOICES[v]
            for b0, b1, midi in notes:
                st.notes.append(core.Note(float(st.barmap.beat_to_sec(float(b0))), float(st.barmap.beat_to_sec(float(b1))), int(midi), 80, key[1], key[0]))
        st.solfa_voices = keep
        st.solfa_assign = [(self.track[v], self.chan[v].value() - 1) for v in range(len(VOICES))]
        st.solfa_for = st.path
        layout = st.current_custom()
        if layout:                                                 # the layout's sol-fa staves take exactly these voices
            slots = [i for i, x in enumerate(layout["staves"]) if x.get("type") == "solfa"]
            for v, i in zip(range(len(VOICES)), slots):
                layout["staves"][i]["voices"] = [list(st.solfa_assign[v])]
            import layouts
            layouts.save(st.settings, st.custom_layouts)
            st.update_name_hint()
        st.solfa_text = [[c.text() for c in row] for row in self.cells]
        st.solfa_doh = self.doh_pc()
        st.after_edit()
        self.strip.update()
        self.status.setText(f"Applied: {sum(len(x) for x in per_voice)} notes on tracks {[self.track[v] + 1 for v in range(len(VOICES)) if per_voice[v]]}.")

    def restore_text(self):
        text = getattr(self.stave, "solfa_text", None) if getattr(self.stave, "solfa_for", None) == self.stave.path else None
        if text and len(text) == len(self.cells) and all(len(r) == len(c) for r, c in zip(text, self.cells)):
            for row, texts in zip(self.cells, text):
                for cell, t in zip(row, texts):
                    cell.setText(t)
            self.doh.setCurrentIndex(getattr(self.stave, "solfa_doh", self.doh.currentIndex()))
        self.recheck()
        mine = getattr(self.stave, "solfa_voices", set()) if getattr(self.stave, "solfa_for", None) == self.stave.path else set()
        self.strip.hidden_voices = set(mine)
        self.strip.update()
