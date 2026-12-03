"""Keyboard editing for the piano roll: an edit cursor you move over the grid and write notes with, shown by a status bar that says what is on.

CHANGELOG
2026-12-03  Latency (v2.1.1-05): the score is engraved once when the keys pause (Stave.changed), and the bar says "score updating..." / "score up to date".
2026-12-03  Rewritten (v2.1.1-04): ONE meaning per key. The arrows always move the cursor (only after G do they move the notes); the selection never
            changes what a key does. Space writes a note and steps on; Enter writes / removes a note without stepping, so chords are built by moving
            Up / Down and pressing Enter; 3 5 7 8 add that interval above the cursor in the key; Shift+Space steps on without writing; [ ] is the length
            of the next notes, Shift+[ ] resizes the selection. A status bar (key_hud) shows EDIT / GRAB, bar and beat, pitch, length, the chord under the
            cursor and the keys that matter; the keyboard focus is put back after every edit (it was lost when the roll was rebuilt).
2026-11-29  Step entry (v2.0.9-105): KeyEditor.copy_forward().
2026-11-29  Key tips (v2.0.9-104): TIPS rows for the hold-a-modifier card.
2026-11-29  New (v2.0.9-101): KeyEditor - edit mode (roll Edit > Keyboard edit mode, Ctrl+K), a cursor on the grid.

The class only needs the Stave (notes, barmap, roll, snap_unit(), push_undo(), after_edit(), audition(), delete_notes(), nudge(), transpose_selected()).
"""
from PySide6.QtCore import QRectF, Qt, QTimer
from PySide6.QtGui import QBrush, QColor, QPen
from PySide6.QtWidgets import QGraphicsRectItem, QLabel, QMenu

import core
import key_hud
import pitch_spin
import roll_widgets

KEYS = [
    ("Left / Right", "cursor one grid step (Ctrl: one beat)"),
    ("Up / Down", "cursor one semitone (Ctrl: octave) - you hear it"),
    ("Space", "write a note at the cursor and step on (the next Space writes the next one: same pitch and length)"),
    ("Shift+Space", "step on without writing (a rest)"),
    ("Enter", "write a note at the cursor and STAY / remove it if it is there - build a chord: Up, Enter, Up, Enter"),
    ("3  5  7  8", "add the note a third / fifth / seventh / octave above the cursor (in the key), staying put"),
    ("[   ]", "length of the next notes (the cursor box shows it);  Shift+[ ]  resize the selected notes"),
    ("PgUp / PgDn", "cursor one bar back / forward"),
    ("Tab / Shift+Tab", "jump to the next / previous note"),
    ("S", "select the note under the cursor (Shift+S: add);  Shift+arrows select what the cursor sweeps over"),
    ("G", "GRAB the selection: the arrows now move the notes;  G / Enter / Esc drops them"),
    ("+   -", "louder / softer (selection)"),
    ("Delete", "delete the selection, else the note under the cursor (Shift+Delete: the whole chord here)"),
    ("P", "play / stop"),
    ("Esc", "drop, then clear the selection, then leave edit mode"),
    ("?", "this list"),
]


TIPS = {
    "shift": [("Shift + Space", "step on without writing"), ("Shift + arrows", "select what the cursor sweeps over"), ("Shift + [ ]", "resize the selected notes"),
              ("Shift + Delete", "delete the whole chord here")],
    "ctrl": [("Ctrl + Left / Right", "cursor one beat"), ("Ctrl + Up / Down", "octave"), ("Ctrl + K", "leave keyboard edit mode")],
    "alt": [("Alt + Up / Down", "keys taller / shorter")],
}
INTERVALS = {"3": 2, "5": 4, "7": 6, "8": 7}          # key -> steps up the key's scale


class KeyEditor:
    def __init__(self, stave):
        self.st = stave
        self.on = False
        self.beat = 0.0
        self.pitch = 60
        self.length = None              # beats of the notes written; None = the roll's "new note" length
        self.anchor = None              # (beat, pitch) where a Shift-selection started
        self.grab = False
        self.item = None
        self.help = None
        self.hud = None
        self.last = ""                  # what the last command did, shown in the status bar

    # ---- mode
    def set_on(self, on):
        on = bool(on)
        if on == self.on:
            return
        self.on, self.anchor, self.grab = on, None, False
        roll = self.st.roll
        if on:
            notes = self.st.selected_notes()
            if notes:
                self.beat, self.pitch = self.st.barmap.sec_to_beat(notes[0].start), notes[0].pitch
            roll.setFocus()
            self.last = "edit mode on"
            self.st.statusBar().showMessage("Keyboard edit mode: arrows move the cursor, Space writes a note, Enter builds a chord, ? lists the keys.")
            self.redraw()
            if str(self.st.settings.value("keyedit_help_seen", "")) != "1":
                self.st.settings.setValue("keyedit_help_seen", "1")
                self.show_help(True)
        else:
            self.show_help(False)
            self.redraw()
            if self.hud is not None:
                self.hud.hide()
        hook = getattr(self, "on_change", None)
        if hook:
            hook(self.on)

    def unit(self):
        return max(1e-3, float(self.st.snap_unit()))

    def insert_beats(self):
        return self.length or float(dict(self.st.LENGTHS).get(self.st.new_len.currentText(), 1.0))

    def length_name(self):
        beats = self.insert_beats()
        for name, value in self.st.LENGTHS:
            if abs(value - beats) < 1e-6:
                return name.split("(")[0].strip().replace(" note", "")
        return f"{beats:g} beats"

    # ---- the cursor on the roll
    def redraw(self):
        """(Re)create the cursor rectangle; called after every roll rebuild (RollView.populate)."""
        roll = self.st.roll
        self.item = None
        if not self.on or roll.scene() is None:
            self.hud_update()
            return
        self.item = QGraphicsRectItem()
        self.item.setPen(QPen(QColor(255, 200, 40), 2))
        self.item.setBrush(QBrush(QColor(255, 200, 40, 50)))
        self.item.setZValue(25)
        roll.scene().addItem(self.item)
        self._place(scroll=False)

    def _place(self, scroll=True):
        self.hud_update()
        if self.item is None:
            return
        roll, bm = self.st.roll, self.st.barmap
        row = roll_widgets.ROW
        x0 = bm.beat_to_sec(self.beat) * roll.pps
        x1 = bm.beat_to_sec(self.beat + self.insert_beats()) * roll.pps
        y = (roll.top - self.pitch) * row
        self.item.setRect(QRectF(x0, y, max(4.0, x1 - x0), row))
        if scroll:
            roll.ensureVisible(self.item, 80, 40)

    def _refocus(self):
        """An edit rebuilds the roll, which can take the keyboard focus with it: put it back."""
        roll = self.st.roll
        QTimer.singleShot(0, lambda: roll.setFocus() if self.on and roll.isVisible() else None)

    # ---- the status bar
    def chord_here(self):
        bm = self.st.barmap
        return sorted(n.pitch for n in self.st.notes if abs(bm.sec_to_beat(n.start) - self.beat) < 0.01)

    def hud_update(self):
        if not self.on:
            return
        if self.hud is None:
            self.hud = key_hud.KeyHud(self.st.roll.viewport())
        bm, st = self.st.barmap, self.st
        bar = bm.bar_of_beat(self.beat)
        into = self.beat - float(bm.cumulative()[bar])
        selected = len(st.selected_notes())
        if self.grab:
            chip, colour, hint = "GRAB", key_hud.COLOURS["grab"], "arrows move the notes &middot; G / Enter / Esc drop them"
        else:
            chip, colour = "EDIT", key_hud.COLOURS["edit"]
            hint = ("Space write + next &middot; Enter chord note &middot; 3 5 7 8 add interval &middot; [ ] length &middot; G grab &middot; ? keys &middot; Esc leave")
        chord = self.chord_here()
        parts = [f"bar {bar + 1}, beat {into + 1:.2f}", f"<b>{pitch_spin.note_name(self.pitch)}</b> ({self.pitch})", f"length {self.length_name()}"]
        parts.append("here: " + " ".join(pitch_spin.note_name(p) for p in chord) if chord else "here: empty")
        if selected:
            parts.append(f"<span style='color:{key_hud.COLOURS['select']}'>{selected} selected</span>")
        if self.last:
            parts.append(f"<i>{self.last}</i>")
        parts.append(self.st.engrave_chip())
        self.hud.show_state(chip, colour, parts, hint)

    # ---- what the cursor covers
    def note_at_cursor(self):
        bm = self.st.barmap
        best = None
        for n in self.st.notes:
            if n.pitch != self.pitch:
                continue
            a, b = bm.sec_to_beat(n.start), bm.sec_to_beat(n.end)
            if a - 1e-6 <= self.beat < b - 1e-6:
                if best is None or abs(a - self.beat) < abs(bm.sec_to_beat(best.start) - self.beat):
                    best = n
        return best

    def note_starting_here(self, pitch=None):
        bm = self.st.barmap
        pitch = self.pitch if pitch is None else pitch
        for n in self.st.notes:
            if n.pitch == pitch and abs(bm.sec_to_beat(n.start) - self.beat) < 0.01:
                return n
        return None

    def _select(self, notes):
        st = self.st
        st.sel_notes = {id(n) for n in notes}
        st.roll.apply_selection(st.sel_notes)
        st.mark_score()
        self.hud_update()

    def _sweep(self):
        """Select the notes inside the rectangle between the anchor and the cursor."""
        if self.anchor is None:
            return
        bm = self.st.barmap
        b0, b1 = sorted((self.anchor[0], self.beat))
        p0, p1 = sorted((self.anchor[1], self.pitch))
        b1 += self.unit()
        self._select([n for n in self.st.notes
                      if p0 <= n.pitch <= p1 and bm.sec_to_beat(n.start) < b1 - 1e-6 and bm.sec_to_beat(n.end) > b0 + 1e-6])

    # ---- moving the cursor
    def move(self, dbeat=0.0, dpitch=0, extend=False):
        if extend and self.anchor is None:
            self.anchor = (self.beat, self.pitch)
        if not extend:
            self.anchor = None
        self.beat = max(0.0, round(self.beat + dbeat, 4))
        self.pitch = max(0, min(127, self.pitch + dpitch))
        if dpitch:
            self._hear(self.pitch, 70)
        if extend:
            self._sweep()
        self._place()

    def jump_to(self, beat, pitch=None):
        self.anchor = None
        self.beat = max(0.0, beat)
        if pitch is not None:
            self.pitch = pitch
        self._place()

    def step_note(self, direction):
        bm = self.st.barmap
        starts = sorted({(round(bm.sec_to_beat(n.start), 4), n.pitch) for n in self.st.notes})
        if not starts:
            return
        here = (round(self.beat, 4), self.pitch)
        later = [s for s in starts if s > here] if direction > 0 else [s for s in starts if s < here]
        b, p = (later[0] if direction > 0 else later[-1]) if later else (starts[0] if direction > 0 else starts[-1])
        self.jump_to(b, p)
        n = self.note_at_cursor()
        if n is not None:
            self._select([n])

    def _hear(self, pitch, vel=80):
        if str(self.st.settings.value("hear_clicks", "true")).lower() != "false":
            self.st.audition(pitch, vel)

    # ---- writing
    def _new_note(self, pitch, beat, beats):
        st, bm = self.st, self.st.barmap
        av = getattr(st, "active_voice", None)           # the active track chosen in the Track / Roll editor
        track, channel = (av[0], av[1]) if av else ((st.notes[-1].track, st.notes[-1].ch) if st.notes else (0, 0))
        return core.Note(bm.beat_to_sec(beat), bm.beat_to_sec(beat + beats), pitch, 80, channel, track)

    def _commit(self, add=(), remove=(), message=""):
        """One undo step, one rebuild; then the focus and the status bar."""
        st = self.st
        if not add and not remove:
            return
        st.push_undo()
        if remove:
            ids = {id(n) for n in remove}
            st.notes[:] = [n for n in st.notes if id(n) not in ids]
            st.sel_notes = {i for i in st.sel_notes if i not in ids}
        st.notes.extend(add)
        self.last = message
        st.after_edit()
        self._refocus()
        self.hud_update()

    def space(self, rest=False):
        """Space: write a note at the cursor (unless one starts there) and step on by its length. rest=True steps on without writing."""
        beats = self.insert_beats()
        if not rest and self.note_starting_here() is None:
            self._commit(add=[self._new_note(self.pitch, self.beat, beats)], message=f"wrote {pitch_spin.note_name(self.pitch)}")
            self._hear(self.pitch)
        elif not rest:
            self.last = f"{pitch_spin.note_name(self.pitch)} is already here"
        else:
            self.last = "rest"
        self.beat = round(self.beat + beats, 4)
        self._place()

    write_note = space                      # the roll window's Space shortcut

    def toggle_note(self):
        """Enter: write a note at the cursor, or remove the one that starts there - the cursor stays, so a chord is Up, Enter, Up, Enter."""
        here = self.note_starting_here()
        if here is not None:
            self._commit(remove=[here], message=f"removed {pitch_spin.note_name(self.pitch)}")
            return
        self._commit(add=[self._new_note(self.pitch, self.beat, self.insert_beats())], message=f"chord note {pitch_spin.note_name(self.pitch)}")
        self._hear(self.pitch)

    def add_interval(self, steps):
        """3 / 5 / 7 / 8: the note `steps` places up the key's scale from the cursor, at the cursor's time; the cursor stays."""
        pcs = self.st._scale_pcs()
        ladder = [m for m in range(128) if m % 12 in pcs]
        above = [m for m in ladder if m > self.pitch]
        if len(above) < steps:
            return
        target = above[steps - 1]
        if self.note_starting_here(target) is not None:
            self.last = f"{pitch_spin.note_name(target)} is already here"
            self.hud_update()
            return
        self._commit(add=[self._new_note(target, self.beat, self.insert_beats())], message=f"added {pitch_spin.note_name(target)}")
        self._hear(target)

    def copy_forward(self):
        """Step entry from the score: write a copy right after the selected note(s) (same pitch, length, voice). Returns the copies."""
        st = self.st
        notes = st.selected_notes()
        if not notes:
            return []
        bm = st.barmap
        first = min(bm.sec_to_beat(n.start) for n in notes)
        span = max(0.0625, max(bm.sec_to_beat(n.end) for n in notes) - first)
        st.push_undo()
        copies = []
        for n in notes:
            a, b = bm.sec_to_beat(n.start) + span, bm.sec_to_beat(n.end) + span
            copies.append(core.Note(bm.beat_to_sec(a), bm.beat_to_sec(b), n.pitch, n.vel, n.ch, n.track, n.stave, n.mute))
        st.notes.extend(copies)
        st.sel_notes = {id(c) for c in copies}
        st.after_edit()
        return copies

    def length_step(self, direction, selection=False):
        st = self.st
        step = self.unit() * direction
        notes = st.selected_notes() if selection else []
        if selection and not notes:
            self.last = "nothing selected to resize"
            self.hud_update()
            return
        if not selection:
            values = sorted({float(v) for _n, v in st.LENGTHS})          # whole ... sixteenth: [ ] walk the note values, not the grid
            now = self.insert_beats()
            i = min(range(len(values)), key=lambda k: abs(values[k] - now))
            self.length = values[max(0, min(len(values) - 1, i + (1 if direction > 0 else -1)))]
            self.last = f"next notes: {self.length_name()}"
            self._place()
            return
        st.push_undo()
        bm = st.barmap
        for n in notes:
            a = bm.sec_to_beat(n.start)
            n.end = bm.beat_to_sec(max(a + self.unit(), bm.sec_to_beat(n.end) + step))
        self.last = f"resized {len(notes)}"
        st.after_edit()
        self._refocus()

    def resize(self, direction):
        """Used by the score keys: the selected notes when there are some, else the length of the next notes."""
        self.length_step(direction, selection=bool(self.st.selected_notes()))

    def louder(self, delta):
        notes = self.st.selected_notes()
        if notes:
            self.st.push_undo()
            for n in notes:
                n.vel = max(1, min(127, n.vel + delta))
            self.st.after_edit()
            self._refocus()

    def delete(self, chord=False):
        bm = self.st.barmap
        if chord:
            notes = [n for n in self.st.notes if abs(bm.sec_to_beat(n.start) - self.beat) < 0.01]
        else:
            notes = self.st.selected_notes()
            if not notes:
                n = self.note_at_cursor()
                notes = [n] if n is not None else []
        if notes:
            self._commit(remove=notes, message=f"deleted {len(notes)}")

    def pick(self, add=False):
        n = self.note_at_cursor()
        if n is None:
            return
        keep = self.st.selected_notes() if add else []
        self._select(keep + [n])

    def toggle_grab(self):
        if not self.st.selected_notes():
            self.last = "select notes first (S, or Shift+arrows)"
            self.hud_update()
            return
        self.grab = not self.grab
        self.last = "grabbed" if self.grab else "dropped"
        self.hud_update()

    def _grab_follow(self):
        notes = self.st.selected_notes()
        if notes:
            self.beat, self.pitch = self.st.barmap.sec_to_beat(notes[0].start), notes[0].pitch
            self._place()

    # ---- keys
    def handle(self, event):
        """True when the key was used. Called from the roll for every key while edit mode is on."""
        if not self.on:
            return False
        key, mods = event.key(), event.modifiers()
        shift = bool(mods & Qt.KeyboardModifier.ShiftModifier)
        ctrl = bool(mods & Qt.KeyboardModifier.ControlModifier)
        text = event.text()
        K = Qt.Key
        if key in (K.Key_Left, K.Key_Right, K.Key_Up, K.Key_Down):
            return self.arrow(key, ctrl, shift)
        if key in (K.Key_PageUp, K.Key_PageDown):
            bm = self.st.barmap
            cum = [float(x) for x in bm.cumulative()]
            bar = bm.bar_of_beat(self.beat)
            if key == K.Key_PageDown:
                self.jump_to(cum[min(len(cum) - 1, bar + 1)])
            else:
                self.jump_to(cum[bar] if self.beat - cum[bar] > 1e-6 else cum[max(0, bar - 1)])
        elif key in (K.Key_Home, K.Key_End):
            if self.st.notes:
                n = min(self.st.notes, key=lambda x: x.start) if key == K.Key_Home else max(self.st.notes, key=lambda x: x.start)
                self.jump_to(self.st.barmap.sec_to_beat(n.start), n.pitch)
        elif key == K.Key_Tab:
            self.step_note(1)
        elif key == K.Key_Backtab:
            self.step_note(-1)
        elif key == K.Key_Space:
            self.space(rest=shift)
        elif key in (K.Key_Return, K.Key_Enter):
            if self.grab:
                self.grab = False
                self.last = "dropped"
                self.hud_update()
            else:
                self.toggle_note()
        elif key in (K.Key_Delete, K.Key_Backspace):
            self.delete(chord=shift)
        elif key == K.Key_Escape:
            if self.grab:
                self.grab = False
                self.last = "dropped"
                self.hud_update()
            elif self.st.sel_notes:
                self.anchor = None
                self._select([])
            else:
                self.set_on(False)
        elif key == K.Key_G and not ctrl:
            self.toggle_grab()
        elif key == K.Key_S and not ctrl:
            self.pick(shift)
        elif text in INTERVALS and not ctrl:
            self.add_interval(INTERVALS[text])
        elif text in ("[", "{"):
            self.length_step(-1, selection=(text == "{" or shift))
        elif text in ("]", "}"):
            self.length_step(1, selection=(text == "}" or shift))
        elif text in ("+", "="):
            self.louder(8)
        elif text in ("-", "_"):
            self.louder(-8)
        elif key == K.Key_P and not ctrl:
            self.st.toggle_play()
        elif text == "?" or key == K.Key_F1:
            self.show_help(self.help is None or not self.help.isVisible())
        else:
            return False
        return True

    def arrow(self, key, ctrl=False, shift=False):
        """Arrow / Shift+arrow / Ctrl+arrow; also reached from the Edit-menu shortcuts that share those keys. Moves the cursor - or, after G, the notes."""
        if not self.on:
            return False
        K = Qt.Key
        if self.grab:
            sign = 1 if key in (K.Key_Right, K.Key_Up) else -1
            if key in (K.Key_Left, K.Key_Right):
                self.st.nudge(sign, fine=ctrl)
            else:
                self.st.transpose_selected((12 if (shift or ctrl) else 1) * sign)
                notes = self.st.selected_notes()
                if notes:
                    self._hear(notes[0].pitch, notes[0].vel)
            self._grab_follow()
            self._refocus()
            return True
        beat = 1.0 if ctrl else self.unit()
        if key == K.Key_Left:
            self.move(-beat, 0, shift)
        elif key == K.Key_Right:
            self.move(beat, 0, shift)
        elif key == K.Key_Up:
            self.move(0.0, 12 if ctrl else 1, shift)
        elif key == K.Key_Down:
            self.move(0.0, -12 if ctrl else -1, shift)
        else:
            return False
        return True

    # ---- the key list
    def show_help(self, show):
        roll = self.st.roll
        if not show:
            if self.help is not None:
                self.help.hide()
            return
        if self.help is None:
            lab = QLabel(roll.viewport())
            lab.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            lab.setStyleSheet("background: rgba(20,24,30,225); color: #e8ecf1; border: 1px solid #f2c94c; border-radius: 6px; padding: 8px;")
            lab.setText("<b>Keyboard edit mode</b><br>" + "<br>".join(f"<b>{k}</b> &nbsp; {v}" for k, v in KEYS))
            self.help = lab
        self.help.adjustSize()
        self.help.move(max(0, roll.viewport().width() - self.help.width() - 12), 12)
        self.help.show()
        self.help.raise_()

    def command_menu(self, pos):
        menu = QMenu(self.st.roll)
        self.fill_menu(menu)
        menu.exec(pos)

    def fill_menu(self, menu):
        """The commands as menu entries (for people who would rather click); used by the roll's right-click menu."""
        act = menu.addAction("Keyboard edit mode (Ctrl+K)")
        act.setCheckable(True)
        act.setChecked(self.on)
        act.toggled.connect(self.set_on)
        menu.addSeparator()
        menu.addAction("Write a note here and step on (Space)", self.space)
        menu.addAction("Write / remove a chord note here (Enter)", self.toggle_note)
        menu.addAction("Select the note here (S)", lambda: self.pick(False))
        menu.addAction("Grab the selection (G)", self.toggle_grab)
        menu.addAction("Longer next notes ( ] )", lambda: self.length_step(1))
        menu.addAction("Shorter next notes ( [ )", lambda: self.length_step(-1))
        menu.addAction("Delete (Del)", self.delete)
        menu.addSeparator()
        menu.addAction("Key list (?)", lambda: self.show_help(True))
        menu.addAction("Leave edit mode (Esc)", lambda: self.set_on(False))
