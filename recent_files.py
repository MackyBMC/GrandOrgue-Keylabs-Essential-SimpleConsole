"""One recent-files list for the whole app (recent_files.json next to the scripts): MIDI takes, MusicXML, Stave projects, organs.

Every open path records here; the File menu ("Open recent") and the Open MIDI pickers read it.

CHANGELOG
2026-12-03  New (v2.1.1-10).
"""
import json
import os
import time

_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "recent_files.json")
LIMIT = 40
KINDS = {".mid": "MIDI", ".midi": "MIDI", ".kar": "MIDI", ".musicxml": "MusicXML", ".xml": "MusicXML", ".mxl": "MusicXML",
         ".ss": "Project", ".organ": "Organ"}


def kind_of(path):
    return KINDS.get(os.path.splitext(path)[1].lower(), "")


def _read():
    try:
        with open(_FILE, encoding="utf-8") as handle:
            data = json.load(handle)
        return [d for d in data if isinstance(d, dict) and d.get("path")]
    except (OSError, ValueError):
        return []


def add(path):
    """Put a file at the top of the list (ignored for kinds the app does not open)."""
    if not path or not kind_of(path):
        return
    path = os.path.normpath(path)
    data = [d for d in _read() if os.path.normcase(d["path"]) != os.path.normcase(path)]
    data.insert(0, {"path": path, "time": time.time()})
    try:
        with open(_FILE, "w", encoding="utf-8") as handle:
            json.dump(data[:LIMIT], handle, indent=1)
    except OSError:
        pass


def items(kinds=None, limit=15):
    """[(path, kind)] newest first; files that no longer exist are left out. kinds: e.g. ("MIDI", "Project")."""
    out = []
    for d in _read():
        kind = kind_of(d["path"])
        if kind and (not kinds or kind in kinds) and os.path.isfile(d["path"]):
            out.append((d["path"], kind))
        if len(out) >= limit:
            break
    return out


def clear():
    try:
        os.remove(_FILE)
    except OSError:
        pass
