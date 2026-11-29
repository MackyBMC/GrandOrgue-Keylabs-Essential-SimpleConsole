"""Note-range spin box: shows a MIDI note as number and letter ("60 (C4)", 60 = middle C) and accepts either when typed:
60, c4, C#3, db2, "48 (C3)". Used for every stave range / split / pedal range of the app. range_text(lo, hi) gives "C3-F4".

CHANGELOG
2026-11-29  New (v2.0.9-96).
"""
import re

from PySide6.QtGui import QValidator
from PySide6.QtWidgets import QSpinBox

NAMES = ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")
_PC = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}
_NOTE = re.compile(r"^([a-gA-G])([#b♯♭]?)(-?\d+)$")


def note_name(value):
    """MIDI number -> 'C4' (60 = C4)."""
    value = int(value)
    return f"{NAMES[value % 12]}{value // 12 - 1}"


def parse_note(text):
    """'60', 'c4', 'C#3', 'db2', '48 (C3)' -> MIDI number, or None when it is not a note."""
    text = re.sub(r"\(.*?\)", "", str(text)).strip().replace(" ", "")
    if re.fullmatch(r"\d+", text):
        return int(text)
    m = _NOTE.match(text)
    if not m:
        return None
    letter, accidental, octave = m.groups()
    shift = 1 if accidental in ("#", "♯") else (-1 if accidental in ("b", "♭") else 0)
    return (int(octave) + 1) * 12 + _PC[letter.lower()] + shift


def range_text(lo, hi):
    return f"{note_name(lo)}-{note_name(hi)}"


class NoteSpinBox(QSpinBox):
    def textFromValue(self, value):
        return f"{value} ({note_name(value)})"

    def valueFromText(self, text):
        found = parse_note(text)
        return self.value() if found is None else max(self.minimum(), min(self.maximum(), found))

    def validate(self, text, pos):
        stripped = re.sub(r"\(.*?\)", "", text).strip()
        if parse_note(text) is not None:
            return QValidator.State.Acceptable, text, pos
        if stripped == "" or re.fullmatch(r"[a-gA-G][#b]?-?", stripped) or "(" in text:
            return QValidator.State.Intermediate, text, pos
        return QValidator.State.Invalid, text, pos
