"""Keyboard editing for the piano roll: an edit cursor you move over the grid, write notes with, and select with.

CHANGELOG
2026-11-29  Step entry (v2.0.9-105): KeyEditor.copy_forward(); Space confirms the selected note(s) and writes a copy after them; with a note selected the arrows change its pitch / time.
2026-11-29  Key tips (v2.0.9-104): TIPS rows for the hold-a-modifier card.
2026-11-29  New (v2.0.9-101): KeyEditor - edit mode (roll Edit > Keyboard edit mode, Ctrl+K), a cursor on the grid, Space writes a note,
            Shift+arrows select a block, G grabs the selection, [ ] / + - change length / velocity, ? shows the key list.

Mode on:  arrows move the cursor (Left/Right one snap step, Up/Down one semitone, Ctrl = beat / octave, PgUp/PgDn one bar, Home/End
          the first / last note); Shift+arrows select the notes the cursor sweeps over; Space writes a note at the cursor and steps on;
          Enter selects the note under the cursor; Tab / Shift+Tab jump to the next / previous note; Del removes; Esc steps back.
The class only needs the Stave (notes, barmap, roll, snap_unit(), add_note_at(), after_edit(), push_undo(), audition()).
"""
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPen
from PySide6.QtWidgets import QGraphicsRectItem, QLabel, QMenu

import core
import roll_widgets

KEYS = [
    ("Left / Right", "cursor one snap step (Ctrl: one beat)"),
    ("Up / Down", "cursor one semitone (Ctrl: octave) - you hear it"),
    ("PgUp / PgDn", "cursor one bar back / forward"),
    ("Home / End", "first / last note"),
    ("Tab / Shift+Tab", "next / previous note start"),
    ("Space", "confirm the note and add the next one (a copy, same pitch and length); with none selected, write one at the cursor"),
    ("Up / Down (note selected)", "change its pitch;  Left / Right nudge it;  Esc lets the arrows move the cursor again"),
    ("Enter", "select / unselect the note under the cursor (Shift: add)"),
    ("Shift + arrows", "select the notes the cursor sweeps over"),
    ("G", "grab the selection: arrows move it, Enter / G / Esc drops it"),
    ("[   ]", "shorter / longer (selection, else the new-note length)"),
    ("+   -", "louder / softer (selection)"),
    ("Delete", "delete the selection (else the note under the cursor)"),
    ("P", "play / stop"),
    ("Esc", "drop, then clear the selection, then leave edit mode"),
    ("?", "this list"),
]


TIPS = {
    "shift": [("Shift + arrows", "select the notes the cursor sweeps over"), ("Shift + Enter", "add the note under the cursor to the selection"),
              ("Shift + Tab", "previous note")],
    "ctrl": [("Ctrl + Left / Right", "nudge a hair (note selected) / cursor one beat"), ("Ctrl + Up / Down", "octave"), ("Ctrl + K", "leave keyboard edit mode")],
    "alt": [("Alt + Up / Down", "keys taller / shorter")],
}


class KeyEditor:
    def __init__(self, stave):
        self.st = stave
        self.on = False
        self.beat = 0.0
        self.pitch = 60
        self.length = None              # beats of the notes Space writes; None = the roll's "new note" length
        self.anchor = None              # (beat, pitch) where a Shift-selection started
        self.grab = False
        self.item = None
        self.help = None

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
            self.st.statusBar().showMessage("Keyboard edit mode: arrows move the cursor, Space writes a note, ? lists the keys.")
            self.redraw()
            if str(self.st.settings.value("keyedit_help_seen", "")) != "1":
                self.st.settings.setValue("keyedit_help_seen", "1")
                self.show_help(True)
        else:
            self.show_help(False)
            self.redraw()
        hook = getattr(self, "on_change", None)
        if hook:
            hook(self.on)

    def unit(self):
        return max(1e-3, float(self.st.snap_unit()))

    def insert_beats(self):
        return self.length or float(dict(self.st.LENGTHS).get(self.st.new_len.currentText(), 1.0))

    # ---- the cursor on the roll
    def redraw(self):
        """(Re)create the cursor rectangle; called after every roll rebuild (RollView.populate)."""
        roll = self.st.roll
        self.item = None
        if not self.on or roll.scene() is None:
            return
        self.item = QGraphicsRectItem()
        self.item.setPen(QPen(QColor(255, 200, 40), 2))
        self.item.setBrush(QBrush(QColor(255, 200, 40, 50)))
        self.item.setZValue(25)
        roll.scene().addItem(self.item)
        self._place(scroll=False)

    def _place(self, scroll=True):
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

    def _select(self, notes):
        st = self.st
        st.sel_notes = {id(n) for n in notes}
        st.roll.apply_selection(st.sel_notes)
        st.mark_score()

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
        if dpitch and str(self.st.settings.value("hear_clicks", "true")).lower() != "false":
            self.st.audition(self.pitch, 70)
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

    # ---- editing
    def copy_forward(self):
        """Step entry: confirm the selected note(s) and write a copy right after them (same pitch, length, voice). Returns the copies."""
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

    def write_note(self):
        """Space: with a note selected, confirm it and add the next one (a copy); with none, write a note at the cursor."""
        st = self.st
        if st.selected_notes():
            copies = self.copy_forward()
            if copies:
                self._grab_follow()
                if str(st.settings.value("hear_clicks", "true")).lower() != "false":
                    st.audition(copies[0].pitch, copies[0].vel)
            return
        n0 = len(st.notes)
        st.add_note_at(st.barmap.beat_to_sec(self.beat), self.pitch, False, self.insert_beats())
        if len(st.notes) > n0:
            self.beat += self.insert_beats()
        self._place()

    def resize(self, direction):
        st = self.st
        notes = st.selected_notes()
        step = self.unit() * direction
        if not notes:
            self.length = max(self.unit(), self.insert_beats() + step)
            self._place()
            return
        st.push_undo()
        bm = st.barmap
        for n in notes:
            a = bm.sec_to_beat(n.start)
            n.end = bm.beat_to_sec(max(a + self.unit(), bm.sec_to_beat(n.end) + step))
        st.after_edit()

    def louder(self, delta):
        notes = self.st.selected_notes()
        if notes:
            self.st.push_undo()
            for n in notes:
                n.vel = max(1, min(127, n.vel + delta))
            self.st.after_edit()

    def delete(self):
        notes = self.st.selected_notes()
        if not notes:
            n = self.note_at_cursor()
            notes = [n] if n is not None else []
        if notes:
            self.st.delete_notes(notes)

    def pick(self, add=False):
        n = self.note_at_cursor()
        if n is None:
            return
        keep = self.st.selected_notes() if add else []
        self._select(keep + [n])

    def toggle_grab(self):
        if not self.st.selected_notes():
            self.st.statusBar().showMessage("Select notes first (Enter, or Shift+arrows).")
            return
        self.grab = not self.grab
        self.st.statusBar().showMessage("Grabbed: arrows move the notes, Enter / G / Esc drops them." if self.grab else "Dropped.")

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
            self.write_note()
        elif key in (K.Key_Return, K.Key_Enter):
            if self.grab:
                self.grab = False
            else:
                self.pick(shift)
        elif key in (K.Key_Delete, K.Key_Backspace):
            self.delete()
        elif key == K.Key_Escape:
            if self.grab:
                self.grab = False
            elif self.st.sel_notes:
                self.anchor = None
                self._select([])
            else:
                self.set_on(False)
        elif key == K.Key_G and not ctrl:
            self.toggle_grab()
        elif text == "[":
            self.resize(-1)
        elif text == "]":
            self.resize(1)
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
        """Arrow / Shift+arrow / Ctrl+arrow; also reached from the Edit-menu shortcuts that share those keys."""
        if not self.on:
            return False
        K = Qt.Key
        if (self.grab or self.st.selected_notes()) and not (shift and not self.grab):      # step entry: the arrows work the note(s) just written / selected
            sign = 1 if key in (K.Key_Right, K.Key_Up) else -1
            if key in (K.Key_Left, K.Key_Right):
                self.st.nudge(sign, fine=ctrl)
            else:
                self.st.transpose_selected((12 if (shift or ctrl) else 1) * sign)
                notes = self.st.selected_notes()
                if notes and str(self.st.settings.value("hear_clicks", "true")).lower() != "false":
                    self.st.audition(notes[0].pitch, notes[0].vel)
            self._grab_follow()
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
        menu.addAction("Write a note here (Space)", self.write_note)
        menu.addAction("Select the note here (Enter)", lambda: self.pick(False))
        menu.addAction("Grab the selection (G)", self.toggle_grab)
        menu.addAction("Longer ( ] )", lambda: self.resize(1))
        menu.addAction("Shorter ( [ )", lambda: self.resize(-1))
        menu.addAction("Delete (Del)", self.delete)
        menu.addSeparator()
        menu.addAction("Key list (?)", lambda: self.show_help(True))
        menu.addAction("Leave edit mode (Esc)", lambda: self.set_on(False))
