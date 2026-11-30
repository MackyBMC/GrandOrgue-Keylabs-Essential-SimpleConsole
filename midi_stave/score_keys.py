"""Keyboard editing for the engraved score (Stave Station): walk from note to note, select, move, write, without the mouse.

CHANGELOG
2026-11-29  Step entry (v2.0.9-105): Space (or N) confirms the selected note(s) and writes a copy after them; Up / Down step the selection through the key (Shift: semitone), Alt+Up / Down walk a chord, P plays.
2026-11-29  Key tips (v2.0.9-104): TIPS rows for the hold-a-modifier card.
2026-11-29  New (v2.0.9-102): ScoreKeys - keyboard edit mode for the score (Ctrl+K in the Stave editor): Left/Right walk the notes, Up/Down
            walk a chord, Shift extends the selection, G grabs, letters set the note name, N writes the next note, ? lists the keys.

Same idea as the roll's key_editor.KeyEditor, but the "cursor" is the selection itself (the engraved heads cannot hold a free cursor).
Needs from the Stave: notes, hidden_tracks, sel_notes, barmap, roll.apply_selection(), mark_score(), selected_notes(), nudge(),
transpose_selected(), add_note_at(), delete_notes(), scroll_to_bar(), audition(), key_editor (resize / louder), preview.
"""
from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QLabel

KEYS = [
    ("Left / Right", "previous / next note (Shift: extend the selection)"),
    ("Up / Down", "the selected note(s) to the next note of the key (Shift: a semitone) - you hear it;  Alt+Up/Down walk a chord"),
    ("PgUp / PgDn", "first note of the previous / next bar"),
    ("Home / End", "first / last note"),
    ("A - G", "set the note name (nearest octave); Shift+letter = sharp"),
    (".   ,", "semitone up / down;   >  <  octave up / down"),
    ("G", "grab: arrows move the selection, G / Esc drops it"),
    ("Space  (or N)", "confirm the note and add the next one: a copy after it, same pitch and length"),
    ("[   ]", "shorter / longer by one grid step"),
    ("+   -", "louder / softer"),
    ("Delete", "delete the selection"),
    ("Enter / P", "hear the selection (step play) / play and stop"),
    ("Esc", "drop, then clear the selection, then leave the mode"),
    ("Ctrl+K   ?", "turn the mode on / off;  this list"),
]
LETTERS = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}


TIPS = {
    "shift": [("Shift + Left / Right", "extend the selection along the notes"), ("Shift + Up / Down", "raise / lower by a semitone"),
              ("Shift + A - G", "set the note name as a sharp")],
    "ctrl": [("Ctrl + Up / Down", "move the selection an octave"), ("Ctrl + K", "leave score keyboard mode")],
    "alt": [("Alt + Up / Down", "walk to the note above / below in the chord")],
}


class ScoreKeys(QObject):
    def __init__(self, stave):
        super().__init__(stave)
        self.st = stave
        self.on = False
        self.grab = False
        self.anchor = None             # id of the note a Shift-selection started from
        self.cur = None                # the note the keys are "on"
        self.help = None
        stave.preview.installEventFilter(self)

    def wants(self, event: QKeyEvent):
        """True for the keys the mode takes over from window shortcuts (tool letters, Return, Space, Shift+arrows ...); Ctrl keys stay the window's."""
        if not self.on:
            return False
        key, ctrl = event.key(), bool(event.modifiers() & Qt.KeyboardModifier.ControlModifier)
        return not ctrl or key in (Qt.Key.Key_Up, Qt.Key.Key_Down)

    def eventFilter(self, obj, event):
        if not isinstance(event, QKeyEvent):
            return False
        kind = event.type()
        if kind == QEvent.Type.ShortcutOverride and self.wants(event):
            event.accept()
            return True
        return kind == QEvent.Type.KeyPress and self.on and self.handle(event)

    # ---- mode
    def set_on(self, on):
        on = bool(on)
        if on == self.on:
            return
        self.on, self.grab, self.anchor = on, False, None
        st = self.st
        if on:
            notes = st.selected_notes()
            self.cur = notes[0] if notes else (self._ordered()[0] if self._ordered() else None)
            st.statusBar().showMessage("Score keyboard mode: arrows walk the notes, ? lists the keys, Esc leaves.")
            if self.cur is not None and not notes:
                self._show([self.cur])
            self._focus()
            if str(st.settings.value("scorekeys_help_seen", "")) != "1":
                st.settings.setValue("scorekeys_help_seen", "1")
                self.show_help(True)
        else:
            self.show_help(False)
            st.statusBar().showMessage("Score keyboard mode off.", 2000)

    def _focus(self):
        pages = self.st.page_widgets
        (pages[0] if pages else self.st.preview).setFocus()

    # ---- helpers
    def _ordered(self):
        hidden = self.st.hidden_tracks
        return sorted((n for n in self.st.notes if (n.track, n.ch) not in hidden), key=lambda n: (n.start, n.pitch))

    def _show(self, notes, hear=True):
        st = self.st
        st.sel_notes = {id(n) for n in notes}
        st.roll.apply_selection(st.sel_notes)
        st.mark_score()
        if notes:
            n = notes[-1] if self.anchor is not None else notes[0]
            if hear and str(st.settings.value("hear_clicks", "true")).lower() != "false":
                st.audition(n.pitch, n.vel)
            try:
                st.scroll_to_bar(st.barmap.bar_of_beat(st.barmap.sec_to_beat(n.start)))
            except Exception:
                pass

    def _goto(self, note, extend):
        order = self._ordered()
        if note is None or not order:
            return
        if extend:
            if self.anchor is None:
                self.anchor = id(self.cur) if self.cur is not None else id(note)
            ids = [id(n) for n in order]
            a = ids.index(self.anchor) if self.anchor in ids else order.index(note)
            b = order.index(note)
            self.cur = note
            self._show(order[min(a, b):max(a, b) + 1])
        else:
            self.anchor, self.cur = None, note
            self._show([note])

    def _step(self, delta, extend):
        order = self._ordered()
        if not order:
            return
        i = order.index(self.cur) if self.cur in order else (0 if delta > 0 else len(order) - 1)
        self._goto(order[max(0, min(len(order) - 1, i + delta))], extend)

    def _chord(self, direction, extend):
        cur = self.cur
        if cur is None:
            return
        same = [n for n in self._ordered() if abs(n.start - cur.start) < 0.03 and n is not cur]
        cand = [n for n in same if (n.pitch > cur.pitch if direction > 0 else n.pitch < cur.pitch)]
        if cand:
            self._goto(min(cand, key=lambda n: abs(n.pitch - cur.pitch)), extend)

    def _bar_jump(self, direction):
        bm, order = self.st.barmap, self._ordered()
        if not order or self.cur is None:
            return
        bar = bm.bar_of_beat(bm.sec_to_beat(self.cur.start))
        target = max(0, bar + direction)
        for n in order:
            if bm.bar_of_beat(bm.sec_to_beat(n.start)) >= target:
                self._goto(n, False)
                return
        self._goto(order[-1], False)

    def _set_letter(self, pc, sharp):
        notes = self.st.selected_notes()
        if not notes:
            return
        self.st.push_undo()
        for n in notes:
            want = (pc + (1 if sharp else 0)) % 12
            n.pitch = min(range(max(0, n.pitch - 6), min(127, n.pitch + 6) + 1), key=lambda p: (p % 12 != want, abs(p - n.pitch)))
        self.st.after_edit()

    def _write_next(self):
        """Space: confirm the selected note(s) and write a copy right after them (same pitch, length, voice)."""
        st = self.st
        if not st.selected_notes() and self.cur is not None:
            self._show([self.cur], hear=False)
        made = st.key_editor.copy_forward()
        if made:
            self.cur, self.anchor = made[0], None
            self._show(made)

    def _step_pitch(self, direction, chromatic=False):
        """Up / Down on the selected note(s): the next note of the key (Shift: a semitone) - it is heard."""
        st = self.st
        notes = st.selected_notes()
        if not notes and self.cur is not None:
            notes = [self.cur]
            self._show(notes, hear=False)
        if not notes:
            return
        pcs = st._scale_pcs()
        ladder = [m for m in range(128) if m % 12 in pcs]
        st.push_undo()
        for n in notes:
            if chromatic:
                n.pitch = max(0, min(127, n.pitch + direction))
                continue
            beyond = [m for m in ladder if (m > n.pitch if direction > 0 else m < n.pitch)]
            if beyond:
                n.pitch = min(beyond) if direction > 0 else max(beyond)
        st.after_edit()
        if str(st.settings.value("hear_clicks", "true")).lower() != "false":
            st.audition(notes[0].pitch, notes[0].vel)

    # ---- keys
    def handle(self, event: QKeyEvent):
        if not self.on:
            return False
        K, st = Qt.Key, self.st
        key, mods, text = event.key(), event.modifiers(), event.text()
        shift = bool(mods & Qt.KeyboardModifier.ShiftModifier)
        ctrl = bool(mods & Qt.KeyboardModifier.ControlModifier)
        if ctrl and key != K.Key_Up and key != K.Key_Down:
            return False                                    # Ctrl+Z / Ctrl+S / Ctrl+K ... belong to the window
        if self.grab and key in (K.Key_Left, K.Key_Right, K.Key_Up, K.Key_Down):
            if key in (K.Key_Left, K.Key_Right):
                st.nudge(1 if key == K.Key_Right else -1)
            else:
                st.transpose_selected((12 if (shift or ctrl) else 1) * (1 if key == K.Key_Up else -1))
            return True
        if key == K.Key_Left:
            self._step(-1, shift)
        elif key == K.Key_Right:
            self._step(1, shift)
        elif key == K.Key_Up and ctrl:
            st.transpose_selected(12)
        elif key == K.Key_Down and ctrl:
            st.transpose_selected(-12)
        elif key in (K.Key_Up, K.Key_Down) and mods & Qt.KeyboardModifier.AltModifier:
            self._chord(1 if key == K.Key_Up else -1, shift)
        elif key == K.Key_Up:
            self._step_pitch(1, shift)
        elif key == K.Key_Down:
            self._step_pitch(-1, shift)
        elif key == K.Key_PageUp:
            self._bar_jump(-1)
        elif key == K.Key_PageDown:
            self._bar_jump(1)
        elif key == K.Key_Home:
            order = self._ordered()
            self._goto(order[0] if order else None, shift)
        elif key == K.Key_End:
            order = self._ordered()
            self._goto(order[-1] if order else None, shift)
        elif key == K.Key_G:
            if st.selected_notes():
                self.grab = not self.grab
                st.statusBar().showMessage("Grabbed: arrows move the notes, Enter / G / Esc drops them." if self.grab else "Dropped.", 3000)
        elif key in (K.Key_Return, K.Key_Enter) and self.grab:
            self.grab = False
        elif key == K.Key_Space or key == K.Key_N:
            self._write_next()
        elif key in (K.Key_Return, K.Key_Enter):
            st.step_play(1)
        elif key == K.Key_P:
            st.toggle_play()
        elif key in (K.Key_Delete, K.Key_Backspace):
            notes = st.selected_notes()
            if notes:
                st.delete_notes(notes)
                self.cur, self.anchor = None, None
        elif key == K.Key_Escape:
            if self.grab:
                self.grab = False
            elif st.sel_notes:
                self.anchor = None
                self._show([], hear=False)
            else:
                self.set_on(False)
        elif text == "." or text == ",":
            st.transpose_selected(1 if text == "." else -1)
        elif text == ">" or text == "<":
            st.transpose_selected(12 if text == ">" else -12)
        elif text == "[":
            st.key_editor.resize(-1)
        elif text == "]":
            st.key_editor.resize(1)
        elif text in ("+", "="):
            st.key_editor.louder(8)
        elif text in ("-", "_"):
            st.key_editor.louder(-8)
        elif text == "?" or key == K.Key_F1:
            self.show_help(self.help is None or not self.help.isVisible())
        elif text.lower() in LETTERS and not mods & Qt.KeyboardModifier.AltModifier:
            self._set_letter(LETTERS[text.lower()], shift)
        else:
            return False
        return True

    # ---- the key list
    def show_help(self, show):
        view = self.st.preview.viewport()
        if not show:
            if self.help is not None:
                self.help.hide()
            return
        if self.help is None:
            lab = QLabel(view)
            lab.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            lab.setStyleSheet("background: rgba(20,24,30,225); color: #e8ecf1; border: 1px solid #f2c94c; border-radius: 6px; padding: 8px;")
            lab.setText("<b>Score keyboard mode</b><br>" + "<br>".join(f"<b>{k}</b> &nbsp; {v}" for k, v in KEYS))
            self.help = lab
        self.help.adjustSize()
        self.help.move(max(0, view.width() - self.help.width() - 12), 12)
        self.help.show()
        self.help.raise_()
