"""Keyboard editing for the engraved score (Stave Station): walk from chord to chord, select, move, write, without the mouse.

CHANGELOG
2026-12-03  Latency (v2.1.1-05): the bar says "score updating..." / "score up to date" (the score is engraved once when the keys pause).
2026-12-03  Rewritten (v2.1.1-04): the caret is a TIME POSITION (every note that starts there is one chord); Left / Right walk positions, so a chord is
            one stop (it used to be walked note by note, interleaved); Up / Down move the whole chord; Alt+Up / Down narrow to one tone and walk the chord;
            Space copies the chord forward; Shift+Space and 3 5 7 8 add a tone above (in the key); a letter renames ONE selected note, or adds that note to
            a chord; the status bar (key_hud) shows SCORE EDIT / GRAB, bar and beat, the chord, and the keys that matter; the keyboard focus is restored when
            the page is engraved again (it was lost - the keys looked dead after every edit).
2026-11-29  Step entry (v2.0.9-105); Key tips (v2.0.9-104); New (v2.0.9-102).

Same idea as the roll's key_editor.KeyEditor, but the "cursor" is the selection itself (the engraved heads cannot hold a free cursor).
Needs from the Stave: notes, hidden_tracks, sel_notes, barmap, roll.apply_selection(), mark_score(), selected_notes(), nudge(),
transpose_selected(), delete_notes(), scroll_to_bar(), audition(), key_editor (copy_forward / length / louder / _new_note), preview.
"""
from PySide6.QtCore import QEvent, QObject, Qt, QTimer
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QLabel

import key_hud
import pitch_spin

KEYS = [
    ("Left / Right", "previous / next chord or note (Shift: extend the selection)"),
    ("Up / Down", "the selected chord / note to the next note of the key (Shift: a semitone) - you hear it"),
    ("Alt+Up / Down", "narrow to ONE tone of the chord and walk it up / down;  Left / Right widen to the whole chord again"),
    ("Space  (or N)", "confirm and write the next one: a copy after it, same pitch(es) and length"),
    ("Shift+Space   3 5 7 8", "add a third (or 3 / 5 / 7 / 8 above) to the chord, in the key"),
    ("A - G", "ONE note selected: set its name (nearest octave, Shift = sharp);  a chord selected: add that note to the chord"),
    (".   ,", "semitone up / down;   >  <  octave up / down"),
    ("PgUp / PgDn", "first note of the previous / next bar"),
    ("Home / End", "first / last note"),
    ("G", "grab: arrows move the selection, G / Enter / Esc drops it"),
    ("[   ]", "shorter / longer by one grid step (the selection)"),
    ("+   -", "louder / softer"),
    ("Delete", "delete the selection"),
    ("Enter / P", "hear the selection (step play) / play and stop"),
    ("Esc", "drop, then clear the selection, then leave the mode"),
    ("Ctrl+K   ?", "turn the mode on / off;  this list"),
]
LETTERS = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
INTERVALS = {"3": 2, "5": 4, "7": 6, "8": 7}
SAME = 0.03                                     # seconds: notes starting this close are one chord


TIPS = {
    "shift": [("Shift + Left / Right", "extend the selection along the chords"), ("Shift + Up / Down", "raise / lower by a semitone"),
              ("Shift + Space", "add a third to the chord"), ("Shift + A - G", "set the note name as a sharp")],
    "ctrl": [("Ctrl + Up / Down", "move the selection an octave"), ("Ctrl + K", "leave score keyboard mode")],
    "alt": [("Alt + Up / Down", "narrow to one tone and walk the chord")],
}


class ScoreKeys(QObject):
    def __init__(self, stave):
        super().__init__(stave)
        self.st = stave
        self.on = False
        self.grab = False
        self.anchor = None             # start time of the position a Shift-selection started from
        self.pos = None                # the start time (seconds) the keys are "on"
        self.help = None
        self.hud = None
        self.last = ""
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
            order = self._positions()
            self.pos = notes[0].start if notes else (order[0] if order else None)
            self.last = "score edit on"
            st.statusBar().showMessage("Score keyboard mode: arrows walk the chords, ? lists the keys, Esc leaves.")
            if self.pos is not None and not notes:
                self._show(self._group(self.pos), hear=False)
            self._focus()
            self.hud_update()
            if str(st.settings.value("scorekeys_help_seen", "")) != "1":
                st.settings.setValue("scorekeys_help_seen", "1")
                self.show_help(True)
        else:
            self.show_help(False)
            if self.hud is not None:
                self.hud.hide()
            st.statusBar().showMessage("Score keyboard mode off.", 2000)

    def _focus(self):
        pages = self.st.page_widgets
        (pages[0] if pages else self.st.preview).setFocus()

    def regain_focus(self):
        """The pages were engraved again (an edit): the old page - and the keyboard focus with it - is gone, so take the focus back and redraw the bar."""
        if self.on:
            QTimer.singleShot(0, self._after_layout)

    def _after_layout(self):
        if self.on:
            self._focus()
            self.hud_update()

    # ---- helpers
    def _visible(self):
        hidden = self.st.hidden_tracks
        return [n for n in self.st.notes if (n.track, n.ch) not in hidden]

    def _positions(self):
        """The start times (seconds) where something begins, one per chord."""
        out = []
        for start in sorted(n.start for n in self._visible()):
            if not out or start - out[-1] > SAME:
                out.append(start)
        return out

    def _group(self, pos):
        return sorted((n for n in self._visible() if abs(n.start - pos) <= SAME), key=lambda n: n.pitch)

    def _nearest_index(self, order):
        if self.pos is None:
            return 0
        return min(range(len(order)), key=lambda i: abs(order[i] - self.pos))

    def _show(self, notes, hear=True):
        st = self.st
        st.sel_notes = {id(n) for n in notes}
        st.roll.apply_selection(st.sel_notes)
        st.mark_score()
        if notes:
            self.pos = notes[0].start
            n = notes[-1]
            if hear:
                self._hear(n)
            try:
                st.scroll_to_bar(st.barmap.bar_of_beat(st.barmap.sec_to_beat(n.start)))
            except Exception:
                pass
        self.hud_update()

    def _hear(self, note):
        if str(self.st.settings.value("hear_clicks", "true")).lower() != "false":
            self.st.audition(note.pitch, note.vel)

    def _goto(self, index, extend):
        order = self._positions()
        if not order:
            return
        index = max(0, min(len(order) - 1, index))
        if extend:
            if self.anchor is None:
                self.anchor = self.pos if self.pos is not None else order[index]
            a = min(range(len(order)), key=lambda i: abs(order[i] - self.anchor))
            lo, hi = sorted((a, index))
            notes = [n for k in range(lo, hi + 1) for n in self._group(order[k])]
        else:
            self.anchor = None
            notes = self._group(order[index])
        self._show(notes)
        self.pos = order[index]

    def _step(self, delta, extend):
        order = self._positions()
        if order:
            self._goto(self._nearest_index(order) + delta, extend)

    def _tone(self, direction):
        """Alt+Up / Down: narrow to one tone of the chord (the top / bottom one first), then walk it."""
        sel = self.st.selected_notes()
        if self.pos is None:
            return
        group = self._group(self.pos)
        if not group:
            return
        if len(sel) != 1:
            pick = group[-1] if direction > 0 else group[0]
        else:
            ordered = [n for n in group if n is not sel[0]]
            above = [n for n in ordered if (n.pitch > sel[0].pitch if direction > 0 else n.pitch < sel[0].pitch)]
            pick = (min(above, key=lambda n: n.pitch) if direction > 0 else max(above, key=lambda n: n.pitch)) if above else sel[0]
        self._show([pick])
        self.last = f"one tone: {pitch_spin.note_name(pick.pitch)}"
        self.hud_update()

    def _bar_jump(self, direction):
        bm, order = self.st.barmap, self._positions()
        if not order:
            return
        bar = bm.bar_of_beat(bm.sec_to_beat(order[self._nearest_index(order)]))
        target = max(0, bar + direction)
        for i, start in enumerate(order):
            if bm.bar_of_beat(bm.sec_to_beat(start)) >= target:
                self._goto(i, False)
                return
        self._goto(len(order) - 1, False)

    def _ensure_selection(self):
        notes = self.st.selected_notes()
        if not notes and self.pos is not None:
            notes = self._group(self.pos)
            self._show(notes, hear=False)
        return notes

    def _set_letter(self, pc, sharp):
        notes = self._ensure_selection()
        if not notes:
            return
        want = (pc + (1 if sharp else 0)) % 12
        if len(notes) > 1:                                  # a chord: the letter is a new tone of it, not a rename of every tone
            top = max(n.pitch for n in notes)
            pitch = min((p for p in range(top + 1, min(127, top + 12) + 1) if p % 12 == want), default=None)
            if pitch is not None:
                self._add_pitch(notes, pitch)
            return
        self.st.push_undo()
        for n in notes:
            n.pitch = min(range(max(0, n.pitch - 6), min(127, n.pitch + 6) + 1), key=lambda p: (p % 12 != want, abs(p - n.pitch)))
        self.last = f"named {pitch_spin.note_name(notes[0].pitch)}"
        self.st.after_edit()
        self._after_edit()

    def _add_pitch(self, notes, pitch):
        """A new tone at the chord's start with the chord's length and voice; the whole chord stays selected."""
        st = self.st
        base = max(notes, key=lambda n: n.pitch)
        if any(n.pitch == pitch and abs(n.start - base.start) <= SAME for n in self._visible()):
            self.last = f"{pitch_spin.note_name(pitch)} is already in the chord"
            self.hud_update()
            return
        import core
        new = core.Note(base.start, base.end, pitch, base.vel, base.ch, base.track, base.stave, base.mute)
        st.push_undo()
        st.notes.append(new)
        st.sel_notes = {id(n) for n in notes} | {id(new)}
        self.last = f"added {pitch_spin.note_name(pitch)}"
        st.after_edit()
        self._hear(new)
        self._after_edit()

    def _add_interval(self, steps):
        notes = self._ensure_selection()
        if not notes:
            return
        pcs = self.st._scale_pcs()
        ladder = [m for m in range(128) if m % 12 in pcs]
        top = max(n.pitch for n in notes)
        above = [m for m in ladder if m > top]
        if len(above) >= steps:
            self._add_pitch(notes, above[steps - 1])

    def _after_edit(self):
        self._focus()
        self.hud_update()

    def _write_next(self):
        """Space: confirm the selected chord / note and write a copy right after it (same pitches, length, voice)."""
        st = self.st
        self._ensure_selection()
        made = st.key_editor.copy_forward()
        if made:
            self.pos, self.anchor = made[0].start, None
            self.last = f"copied {len(made)} forward"
            self._show(made)
            self._after_edit()

    def _step_pitch(self, direction, chromatic=False):
        """Up / Down on the selected note(s): the next note of the key (Shift: a semitone) - it is heard."""
        st = self.st
        notes = self._ensure_selection()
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
        self._hear(notes[0])
        self._after_edit()

    # ---- the status bar
    def hud_update(self):
        if not self.on:
            return
        st = self.st
        if self.hud is None:
            self.hud = key_hud.KeyHud(st.preview.viewport())
        sel = st.selected_notes()
        if self.grab:
            chip, colour, hint = "GRAB", key_hud.COLOURS["grab"], "arrows move the notes &middot; G / Enter / Esc drop them"
        else:
            chip, colour = "SCORE EDIT", key_hud.COLOURS["edit"]
            hint = ("&larr; &rarr; walk chords &middot; &uarr; &darr; move them &middot; Space copy forward &middot; Shift+Space / 3 5 7 8 add a tone &middot; "
                    "Alt+&uarr;&darr; one tone &middot; G grab &middot; ? keys &middot; Esc leave")
        parts = []
        if sel:
            first = min(sel, key=lambda n: n.start)
            bm = st.barmap
            beat = bm.sec_to_beat(first.start)
            bar = bm.bar_of_beat(beat)
            parts.append(f"bar {bar + 1}, beat {beat - float(bm.cumulative()[bar]) + 1:.2f}")
            names = " ".join(pitch_spin.note_name(n.pitch) for n in sorted(sel, key=lambda n: n.pitch))
            parts.append(f"<b>{'chord' if len(sel) > 1 else 'note'}: {names}</b>")
            parts.append(f"length {bm.sec_to_beat(first.end) - beat:.2f} beats")
        else:
            parts.append("nothing selected: Left / Right pick a chord")
        if self.last:
            parts.append(f"<i>{self.last}</i>")
        parts.append(st.engrave_chip())
        self.hud.show_state(chip, colour, parts, hint)

    # ---- keys
    def handle(self, event: QKeyEvent):
        if not self.on:
            return False
        K, st = Qt.Key, self.st
        key, mods, text = event.key(), event.modifiers(), event.text()
        shift = bool(mods & Qt.KeyboardModifier.ShiftModifier)
        ctrl = bool(mods & Qt.KeyboardModifier.ControlModifier)
        alt = bool(mods & Qt.KeyboardModifier.AltModifier)
        if ctrl and key != K.Key_Up and key != K.Key_Down:
            return False                                    # Ctrl+Z / Ctrl+S / Ctrl+K ... belong to the window
        if self.grab and key in (K.Key_Left, K.Key_Right, K.Key_Up, K.Key_Down):
            if key in (K.Key_Left, K.Key_Right):
                st.nudge(1 if key == K.Key_Right else -1)
            else:
                st.transpose_selected((12 if (shift or ctrl) else 1) * (1 if key == K.Key_Up else -1))
            self._after_edit()
            return True
        if key == K.Key_Left:
            self._step(-1, shift)
        elif key == K.Key_Right:
            self._step(1, shift)
        elif key == K.Key_Up and ctrl:
            st.transpose_selected(12)
            self._after_edit()
        elif key == K.Key_Down and ctrl:
            st.transpose_selected(-12)
            self._after_edit()
        elif key in (K.Key_Up, K.Key_Down) and alt:
            self._tone(1 if key == K.Key_Up else -1)
        elif key == K.Key_Up:
            self._step_pitch(1, shift)
        elif key == K.Key_Down:
            self._step_pitch(-1, shift)
        elif key == K.Key_PageUp:
            self._bar_jump(-1)
        elif key == K.Key_PageDown:
            self._bar_jump(1)
        elif key == K.Key_Home:
            self._goto(0, shift)
        elif key == K.Key_End:
            self._goto(len(self._positions()) - 1, shift)
        elif key == K.Key_G:
            if st.selected_notes():
                self.grab = not self.grab
                self.last = "grabbed" if self.grab else "dropped"
                self.hud_update()
        elif key in (K.Key_Return, K.Key_Enter) and self.grab:
            self.grab = False
            self.last = "dropped"
            self.hud_update()
        elif key == K.Key_Space and shift:
            self._add_interval(2)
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
                self.last = f"deleted {len(notes)}"
                self._after_edit()
        elif key == K.Key_Escape:
            if self.grab:
                self.grab = False
                self.last = "dropped"
                self.hud_update()
            elif st.sel_notes:
                self.anchor = None
                self._show([], hear=False)
            else:
                self.set_on(False)
        elif text == "." or text == ",":
            st.transpose_selected(1 if text == "." else -1)
            self._after_edit()
        elif text == ">" or text == "<":
            st.transpose_selected(12 if text == ">" else -12)
            self._after_edit()
        elif text in ("[", "{"):
            st.key_editor.length_step(-1, selection=True)
            self._after_edit()
        elif text in ("]", "}"):
            st.key_editor.length_step(1, selection=True)
            self._after_edit()
        elif text in ("+", "="):
            st.key_editor.louder(8)
        elif text in ("-", "_"):
            st.key_editor.louder(-8)
        elif text in INTERVALS and not alt:
            self._add_interval(INTERVALS[text])
        elif text == "?" or key == K.Key_F1:
            self.show_help(self.help is None or not self.help.isVisible())
        elif text.lower() in LETTERS and not alt:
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
