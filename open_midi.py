"""One "Open MIDI / take" picker for the main window, the Stave Station and the Piano Roll.

CHANGELOG
2026-12-03  The picker has a "Recent files" view (every kind the app opens, see recent_files.py) and records what is opened (v2.1.1-10).
2026-11-29  Fix: the picker remembers the last folder a file was opened from (lastdir "midi"), Browse... starts there, in every place that opens MIDI (main window, Stave Station, Piano Roll) (v2.0.9-97).
2026-11-25  New: recordings and MIDI files of the takes folder, newest first (double-click opens), plus Browse... for any other file.
"""
from __future__ import annotations

import os
import time

import lastdir
import recent_files

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QComboBox, QDialog, QFileDialog, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPushButton,
                               QVBoxLayout, QWidget)

MIDI_EXT = (".mid", ".midi", ".kar")


def list_midi(folder: str) -> list[str]:
    """MIDI files of a folder, newest first (the _preview.mid scratch file and the _trash folder are left out)."""
    if not folder or not os.path.isdir(folder):
        return []
    out = [os.path.join(folder, n) for n in os.listdir(folder)
           if n.lower().endswith(MIDI_EXT) and not n.startswith("_preview")]
    return sorted(out, key=lambda p: os.path.getmtime(p), reverse=True)


def pick_midi(parent: QWidget | None, folder: str, browse_filter: str = "MIDI files (*.mid *.midi *.kar)",
              title: str = "Open MIDI / take", recent_kinds: tuple = ("MIDI",)) -> str:
    """Return the chosen file path, or "" when cancelled."""
    dialog = QDialog(parent)
    dialog.setWindowTitle(title)
    dialog.resize(520, 420)
    layout = QVBoxLayout(dialog)
    view = QComboBox()
    view.addItems(["Recordings and MIDI files in " + (folder or "(no folder)"), "Recent files"])
    layout.addWidget(view)
    box = QListWidget()

    def fill(*_):
        box.clear()
        if view.currentIndex() == 0:
            rows = [(p_, f"{os.path.basename(p_)}    {time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(p_)))}") for p_ in list_midi(folder)]
        else:
            rows = [(p_, f"{os.path.basename(p_)}    {k_}    {os.path.dirname(p_)}") for p_, k_ in recent_files.items(recent_kinds, 25)]
        for path, text in rows:
            item = QListWidgetItem(text)
            item.setData(Qt.ItemDataRole.UserRole, path)
            item.setToolTip(path)
            box.addItem(item)
        if box.count():
            box.setCurrentRow(0)

    view.currentIndexChanged.connect(fill)
    fill()
    layout.addWidget(box, 1)
    chosen = {"path": ""}

    def accept_current(*_):
        item = box.currentItem()
        if item is not None:
            chosen["path"] = str(item.data(Qt.ItemDataRole.UserRole))
            dialog.accept()

    def browse():
        path, _ = QFileDialog.getOpenFileName(dialog, title, lastdir.get("midi", folder or ""), browse_filter)
        if path:
            chosen["path"] = path
            dialog.accept()

    box.itemDoubleClicked.connect(accept_current)
    row = QHBoxLayout()
    open_button, browse_button, cancel = QPushButton("Open"), QPushButton("Browse..."), QPushButton("Cancel")
    open_button.setDefault(True)
    open_button.clicked.connect(accept_current)
    browse_button.clicked.connect(browse)
    cancel.clicked.connect(dialog.reject)
    row.addStretch(1)
    for button in (open_button, browse_button, cancel):
        row.addWidget(button)
    layout.addLayout(row)
    dialog.exec()
    if chosen["path"]:
        recent_files.add(chosen["path"])
        lastdir.put("midi", chosen["path"])                  # whichever way it was chosen: the next Browse... starts in this folder
    return chosen["path"]
