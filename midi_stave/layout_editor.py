"""Dialog to build, copy and delete custom stave layouts (see layouts.py).

CHANGELOG
2026-11-29  Lowest / Highest are note spin boxes ("48 (C3)"; type 48 or c3) (v2.0.9-96).
2026-11-29  Type column per stave: staff or tonic sol-fa line (v2.0.9-90).
2026-11-28  New (v2.0.9-88): LayoutEditor.
"""
import copy

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QDialog, QDialogButtonBox, QGroupBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit, QListWidget,
                               QPushButton, QSpinBox, QTableWidget, QTableWidgetItem, QVBoxLayout)

import layouts
from pitch_spin import NoteSpinBox

STAVE_COLS = ("Name", "Clef", "Lowest", "Highest", "Voices track:channel (blank = any)", "Role", "Type")


class LayoutEditor(QDialog):
    def __init__(self, parent, current, notes_hint=""):
        super().__init__(parent)
        self.setWindowTitle("Custom stave layouts")
        self.layouts = [copy.deepcopy(x) for x in current]
        self.row = -1
        outer = QVBoxLayout(self)
        outer.setContentsMargins(6, 6, 6, 6)
        outer.setSpacing(4)
        top = QHBoxLayout()
        self.list = QListWidget()
        self.list.setMaximumWidth(210)
        top.addWidget(self.list)
        right = QVBoxLayout()
        self.name = QLineEdit()
        self.name.setPlaceholderText("Layout name")
        right.addWidget(self.name)
        self.table = QTableWidget(0, len(STAVE_COLS))
        self.table.setHorizontalHeaderLabels(STAVE_COLS)
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Stretch)
        self.table.setColumnWidth(0, 120)
        self.table.setColumnWidth(4, 190)
        right.addWidget(self.table)
        row = QHBoxLayout()
        for text, slot in (("Add stave", self.add_stave), ("Remove", self.remove_stave), ("Up", lambda: self.move(-1)), ("Down", lambda: self.move(1))):
            b = QPushButton(text)
            b.clicked.connect(lambda _=False, s=slot: s())
            row.addWidget(b)
        row.addStretch()
        right.addLayout(row)
        box = QGroupBox("Groups (brace / bracket over staves)")
        gl = QVBoxLayout(box)
        self.groups = QTableWidget(0, 3)
        self.groups.setHorizontalHeaderLabels(["From stave", "To stave", "Symbol"])
        self.groups.setMaximumHeight(110)
        gl.addWidget(self.groups)
        grow = QHBoxLayout()
        for text, slot in (("Add group", self.add_group), ("Remove group", self.remove_group)):
            b = QPushButton(text)
            b.clicked.connect(lambda _=False, s=slot: s())
            grow.addWidget(b)
        grow.addStretch()
        gl.addLayout(grow)
        right.addWidget(box)
        top.addLayout(right, 1)
        outer.addLayout(top)
        bottom = QHBoxLayout()
        self.start = QComboBox()
        self.start.addItem("New layout from...")
        self._starts = layouts.presets() + [layouts.from_kind(k, n) for k, n in (("solo", "Solo"), ("grand", "Grand staff"), ("organ", "Organ 2 manuals + pedal"), ("choir", "Choir SATB"))]
        for s in self._starts:
            self.start.addItem(s["name"])
        self.start.activated.connect(self.new_from)
        bottom.addWidget(self.start)
        for text, slot in (("Duplicate", self.duplicate), ("Delete layout", self.delete)):
            b = QPushButton(text)
            b.clicked.connect(lambda _=False, s=slot: s())
            bottom.addWidget(b)
        bottom.addStretch()
        bottom.addWidget(QLabel("Staves are read top to bottom; the first stave that accepts a note gets it (list voice-bound staves first)."))
        outer.addLayout(bottom)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        outer.addWidget(buttons)
        self.list.currentRowChanged.connect(self.select)
        self.refill()
        self.resize(820, 520)

    # ---- list
    def refill(self, keep=0):
        self.list.blockSignals(True)
        self.list.clear()
        for x in self.layouts:
            self.list.addItem(x["name"])
        self.list.blockSignals(False)
        self.row = -1
        if self.layouts:
            self.list.setCurrentRow(max(0, min(keep, len(self.layouts) - 1)))
            self.select(self.list.currentRow())
        else:
            self.select(-1)

    def select(self, row):
        self.commit()
        self.row = row
        self.table.setRowCount(0)
        self.groups.setRowCount(0)
        self.name.setEnabled(row >= 0)
        if row < 0 or row >= len(self.layouts):
            self.name.clear()
            return
        lay = self.layouts[row]
        self.name.setText(lay["name"])
        for s in lay["staves"]:
            self._stave_row(s)
        for g in lay["groups"]:
            self._group_row(g)

    def commit(self):
        """Write the editor's current contents back into the layout being edited."""
        if not (0 <= self.row < len(self.layouts)):
            return
        staves = []
        for r in range(self.table.rowCount()):
            def text(c):
                it = self.table.item(r, c)
                return it.text() if it else ""
            clef = self.table.cellWidget(r, 1)
            lo, hi = self.table.cellWidget(r, 2), self.table.cellWidget(r, 3)
            staves.append({"name": text(0).strip() or "Stave", "clef": clef.currentText() if isinstance(clef, QComboBox) else "treble",
                           "lo": lo.value() if isinstance(lo, QSpinBox) else 0, "hi": hi.value() if isinstance(hi, QSpinBox) else 127,
                           "voices": layouts.parse_voices(text(4)), "role": text(5).strip(),
                           "type": kind.currentText() if isinstance(kind := self.table.cellWidget(r, 6), QComboBox) else "staff"})
        groups = []
        for r in range(self.groups.rowCount()):
            a, b, sym = self.groups.cellWidget(r, 0), self.groups.cellWidget(r, 1), self.groups.cellWidget(r, 2)
            if isinstance(a, QSpinBox) and isinstance(b, QSpinBox) and isinstance(sym, QComboBox):
                groups.append({"from": a.value() - 1, "to": b.value() - 1, "symbol": sym.currentText()})
        clean = layouts.normalise({"name": self.name.text(), "staves": staves, "groups": groups})
        if clean:
            self.layouts[self.row] = clean
            item = self.list.item(self.row)
            if item:
                item.setText(clean["name"])

    # ---- staves
    def _stave_row(self, s):
        r = self.table.rowCount()
        self.table.insertRow(r)
        self.table.setItem(r, 0, QTableWidgetItem(s["name"]))
        clef = QComboBox()
        clef.addItems(layouts.CLEFS)
        clef.setCurrentText(s["clef"])
        self.table.setCellWidget(r, 1, clef)
        for c, key in ((2, "lo"), (3, "hi")):
            spin = NoteSpinBox()
            spin.setRange(0, 127)
            spin.setValue(int(s[key]))
            self.table.setCellWidget(r, c, spin)
        self.table.setItem(r, 4, QTableWidgetItem(layouts.voices_text(s["voices"])))
        self.table.setItem(r, 5, QTableWidgetItem(s["role"]))
        kind = QComboBox()
        kind.addItems(("staff", "solfa"))
        kind.setCurrentText(s.get("type", "staff"))
        self.table.setCellWidget(r, 6, kind)

    def add_stave(self):
        if self.row >= 0:
            self._stave_row({"name": "New stave", "clef": "treble", "lo": 0, "hi": 127, "voices": [], "role": "", "type": "staff"})

    def remove_stave(self):
        r = self.table.currentRow()
        if r >= 0 and self.table.rowCount() > 1:
            self.table.removeRow(r)

    def move(self, step):
        self.commit()
        r = self.table.currentRow()
        if not (0 <= self.row < len(self.layouts)) or r < 0:
            return
        staves = self.layouts[self.row]["staves"]
        t = r + step
        if 0 <= t < len(staves):
            staves[r], staves[t] = staves[t], staves[r]
            self.select(self.row)
            self.table.selectRow(t)

    # ---- groups
    def _group_row(self, g):
        r = self.groups.rowCount()
        self.groups.insertRow(r)
        for c, key in ((0, "from"), (1, "to")):
            spin = QSpinBox()
            spin.setRange(1, 40)
            spin.setValue(int(g[key]) + 1)
            self.groups.setCellWidget(r, c, spin)
        sym = QComboBox()
        sym.addItems(layouts.SYMBOLS)
        sym.setCurrentText(g["symbol"])
        self.groups.setCellWidget(r, 2, sym)

    def add_group(self):
        if self.row >= 0:
            self._group_row({"from": 0, "to": max(0, self.table.rowCount() - 1), "symbol": "bracket"})

    def remove_group(self):
        r = self.groups.currentRow()
        if r >= 0:
            self.groups.removeRow(r)

    # ---- layouts
    def new_from(self, index):
        if index <= 0:
            return
        self.commit()
        lay = copy.deepcopy(self._starts[index - 1])
        self.layouts.append(lay)
        self.start.setCurrentIndex(0)
        self.refill(len(self.layouts) - 1)

    def duplicate(self):
        self.commit()
        if 0 <= self.row < len(self.layouts):
            lay = copy.deepcopy(self.layouts[self.row])
            lay["name"] += " copy"
            self.layouts.append(lay)
            self.refill(len(self.layouts) - 1)

    def delete(self):
        if 0 <= self.row < len(self.layouts):
            del self.layouts[self.row]
            self.row = -1
            self.refill(0)

    def result_layouts(self):
        self.commit()
        seen, out = set(), []
        for x in self.layouts:
            name = x["name"]
            while name in seen:
                name += " (2)"
            seen.add(name)
            out.append(dict(x, name=name))
        return out
