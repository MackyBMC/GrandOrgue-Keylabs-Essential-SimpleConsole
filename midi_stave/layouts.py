"""Custom stave layouts: your own named sets of staves (SATB + Organ, Sol-fa + accompaniment ...) stored in the Stave Station settings.

A layout is plain data (so it travels in the .ss project and to the engraving process):
  {"name": str,
   "staves": [{"name", "clef": "treble"|"bass", "lo", "hi", "voices": [[track, channel], ...], "role": ""}],
   "groups": [{"from": i, "to": j, "symbol": "brace"|"bracket"|"line"|"none"}]}
Staves are read top to bottom. A stave with voices takes only those (track, channel) voices; a stave without takes any voice whose
pitch falls in lo..hi. The FIRST stave that accepts a note gets it, so list the voice-bound staves (choir) before the range staves (organ).

CHANGELOG
2026-11-29  Stave "type": "staff" or "solfa" (tonic sol-fa line); preset "Tonic sol-fa SATB + Organ" (v2.0.9-90).
2026-11-28  specs_from() returns a StaveList whose .groups are the layout's groups (v2.0.9-89: the engraver draws them).
2026-11-28  New (v2.0.9-88): layout data model, validation, ready-made starting points and storage.
"""
import json

import core

SYMBOLS = ("brace", "bracket", "line", "none")
CLEFS = ("treble", "bass")


def normalise(raw):
    """A clean copy of a layout (bad values clamped / dropped), or None when it has no usable staves."""
    if not isinstance(raw, dict):
        return None
    staves = []
    for s in raw.get("staves") or []:
        if not isinstance(s, dict):
            continue
        try:
            lo, hi = int(s.get("lo", 0)), int(s.get("hi", 127))
        except (TypeError, ValueError):
            lo, hi = 0, 127
        lo, hi = max(0, min(127, lo)), max(0, min(127, hi))
        voices = []
        for v in s.get("voices") or []:
            try:
                voices.append([int(v[0]), int(v[1])])
            except (TypeError, ValueError, IndexError, KeyError):
                pass
        staves.append({"name": str(s.get("name") or "Stave"), "clef": s.get("clef") if s.get("clef") in CLEFS else "treble",
                       "lo": min(lo, hi), "hi": max(lo, hi), "voices": voices, "role": str(s.get("role") or ""),
                       "type": "solfa" if s.get("type") == "solfa" else "staff"})
    if not staves:
        return None
    groups = []
    for g in raw.get("groups") or []:
        try:
            a, b = int(g["from"]), int(g["to"])
        except (TypeError, ValueError, KeyError):
            continue
        if 0 <= a <= b < len(staves) and g.get("symbol") in SYMBOLS:
            groups.append({"from": a, "to": b, "symbol": g["symbol"]})
    return {"name": str(raw.get("name") or "My layout").strip() or "My layout", "staves": staves, "groups": groups}


class StaveList(list):
    """A list of core.StaveSpec that also carries the layout's groups (render.build_score reads `.groups`)."""
    groups: list | None = None


def specs_from(layout):
    """core.StaveSpec list of a layout (what the engraver and the roll use)."""
    clean = normalise(layout) or {"staves": [], "groups": []}
    result = StaveList(core.StaveSpec(s["name"], s["clef"], s["lo"], s["hi"], (), tuple((v[0], v[1]) for v in s["voices"]), role=s["role"],
                                   style="solfa" if s["type"] == "solfa" else "")
                       for s in clean["staves"])
    if not result:
        result.append(core.StaveSpec("Solo"))
    result.groups = [dict(g) for g in clean.get("groups", [])]
    return result


def from_kind(kind, name=None, organ=None):
    """A layout copied from one of the built-in kinds ('grand', 'organ', 'choir' ...), as a starting point to edit."""
    specs = core.make_staves(kind, organ=organ)
    staves = [{"name": s.name, "clef": s.clef, "lo": s.lo, "hi": s.hi, "voices": [list(v) for v in s.voices], "role": s.role} for s in specs]
    groups = [{"from": 0, "to": len(staves) - 1, "symbol": "brace" if len(staves) == 2 else "bracket"}] if len(staves) > 1 else []
    return normalise({"name": name or kind, "staves": staves, "groups": groups}) or {"name": name or kind, "staves": [], "groups": []}


def presets():
    """Ready-made starting points offered by the editor."""
    satb = [{"name": "Soprano", "clef": "treble", "lo": 0, "hi": 127, "voices": [[0, 0]], "role": ""},
            {"name": "Alto", "clef": "treble", "lo": 0, "hi": 127, "voices": [[0, 1]], "role": ""},
            {"name": "Tenor", "clef": "bass", "lo": 0, "hi": 127, "voices": [[0, 2]], "role": ""},
            {"name": "Bass", "clef": "bass", "lo": 0, "hi": 127, "voices": [[0, 3]], "role": ""}]
    organ = [{"name": "Manual I", "clef": "treble", "lo": 60, "hi": 127, "voices": [], "role": "manual:0"},
             {"name": "Manual II", "clef": "bass", "lo": 48, "hi": 59, "voices": [], "role": "manual:1"},
             {"name": "Pedal", "clef": "bass", "lo": 0, "hi": 47, "voices": [], "role": "pedal"}]
    out = [{"name": "SATB + Organ (2 manuals + pedal)", "staves": satb + organ,
            "groups": [{"from": 0, "to": 3, "symbol": "bracket"}, {"from": 4, "to": 5, "symbol": "brace"}, {"from": 4, "to": 6, "symbol": "bracket"}]},
           {"name": "SATB + Organ (1 manual + pedal)", "staves": satb + [
               {"name": "Manual", "clef": "treble", "lo": 48, "hi": 127, "voices": [], "role": "manual:0"},
               {"name": "Pedal", "clef": "bass", "lo": 0, "hi": 47, "voices": [], "role": "pedal"}],
            "groups": [{"from": 0, "to": 3, "symbol": "bracket"}, {"from": 4, "to": 5, "symbol": "bracket"}]},
           {"name": "Voices + Piano / Organ accompaniment", "staves": satb[:2] + [
               {"name": "Right hand", "clef": "treble", "lo": 60, "hi": 127, "voices": [], "role": ""},
               {"name": "Left hand", "clef": "bass", "lo": 0, "hi": 59, "voices": [], "role": ""}],
            "groups": [{"from": 2, "to": 3, "symbol": "brace"}]}]
    solfa = [dict(v, type="solfa", name=v["name"] + " (sol-fa)") for v in satb]
    out.append({"name": "Tonic sol-fa SATB + Organ", "staves": solfa + organ,
                "groups": [{"from": 4, "to": 5, "symbol": "brace"}, {"from": 4, "to": 6, "symbol": "bracket"}]})
    return [n for n in (normalise(x) for x in out) if n]


def load(settings):
    """Saved layouts from the QSettings object."""
    try:
        raw = json.loads(str(settings.value("custom_layouts", "") or "[]"))
    except ValueError:
        raw = []
    return [n for n in (normalise(x) for x in raw if isinstance(raw, list)) if n]


def save(settings, layouts):
    settings.setValue("custom_layouts", json.dumps([n for n in (normalise(x) for x in layouts) if n]))


def parse_voices(text):
    """'1:1, 1:2' (track:channel, numbered from 1 as shown) -> [[0, 0], [0, 1]]; blank = any voice."""
    out = []
    for part in text.replace(";", ",").split(","):
        part = part.strip()
        if ":" in part:
            a, _, b = part.partition(":")
            try:
                out.append([max(0, int(a) - 1), max(0, min(15, int(b) - 1))])
            except ValueError:
                pass
    return out


def voices_text(voices):
    return ", ".join(f"{v[0] + 1}:{v[1] + 1}" for v in voices)
