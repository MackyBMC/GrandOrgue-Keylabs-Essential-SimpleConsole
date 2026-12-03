"""Quantised notes -> MusicXML written directly (no music21 stream), for fast engraving.

EXPERIMENTAL (v2.1.1-09). music21's export is the largest part of an engrave (about 1 s); this writer builds the MusicXML text
itself and hands it to Verovio. It covers notes, chords, rests, ties across bars and metre splits, clefs, key, time signatures,
part names and the title. NOT covered yet (the music21 path still does them): dynamics, slurs, staccato, lyrics / sol-fa,
organ braces, setters, toe / heel signs, voices, multi-rests, clef switches, tempo marks. Used only when the setting
"engrave_fast" is on (see engrave_job.run); on any error the caller falls back to music21.

CHANGELOG
2026-12-03  New (v2.1.1-09): build_xml(), a direct MusicXML writer.
"""
from fractions import Fraction
from xml.sax.saxutils import escape

import core
import render

DIV = 48                                                   # divisions per quarter: 1/16, 1/8 triplets and dotted values are whole numbers
TYPES = [(Fraction(4), "whole"), (Fraction(2), "half"), (Fraction(1), "quarter"), (Fraction(1, 2), "eighth"),
         (Fraction(1, 4), "16th"), (Fraction(1, 8), "32nd"), (Fraction(1, 16), "64th")]


def _shape(d):
    """Length in quarters -> (type, dots, triplet) or None when it has no single note shape."""
    d = Fraction(d)
    for base, name in TYPES:
        if d == base:
            return name, 0, False
        if d == base * Fraction(3, 2):
            return name, 1, False
        if d == base * Fraction(7, 4):
            return name, 2, False
        if d * Fraction(3, 2) == base:                     # triplet: three in the time of two
            return name, 0, True
    return None


def _pieces(d):
    """Split a length that has no single shape into shapes that add up to it (greedy, longest first)."""
    d, out = Fraction(d), []
    while d > 0:
        for v in sorted({b for b, _ in TYPES} | {b * Fraction(3, 2) for b, _ in TYPES}, reverse=True):
            if v <= d and _shape(v):
                out.append(v)
                d -= v
                break
        else:
            raise ValueError("length cannot be written")
    return out


def _pitch_xml(midi, spell):
    name = spell[midi % 12]
    step, alter = name[0], (name.count("#") - name.count("-"))
    octave = (midi - alter) // 12 - 1
    a = f"<alter>{alter}</alter>" if alter else ""
    return f"<pitch><step>{step}</step>{a}<octave>{octave}</octave></pitch>"


def _note(dur, shape, pitches, spell, tie):
    name, dots, trip = shape
    out = []
    for i, midi in enumerate(pitches or [None]):
        s = "<note>" + ("<chord/>" if i else "")
        s += "<rest/>" if midi is None else _pitch_xml(midi, spell)
        s += f"<duration>{int(dur * DIV)}</duration>"
        if tie in ("stop", "continue"):
            s += '<tie type="stop"/>'
        if tie in ("start", "continue"):
            s += '<tie type="start"/>'
        s += f"<type>{name}</type>" + "<dot/>" * dots
        if trip:
            s += "<time-modification><actual-notes>3</actual-notes><normal-notes>2</normal-notes></time-modification>"
        if tie and midi is not None:
            s += "<notations>" + ('<tied type="stop"/>' if tie in ("stop", "continue") else "") + \
                 ('<tied type="start"/>' if tie in ("start", "continue") else "") + "</notations>"
        out.append(s + "</note>")
    return "".join(out)


def _rests(length, spell):
    out = []
    for d in _pieces(length):
        out.append(_note(d, _shape(d), None, spell, None))
    return "".join(out)


def build_xml(q, barmap, staves, p):
    """MusicXML text for the quantised notes q laid out on staves (core.StaveSpec list). p: the engrave parameters."""
    transpose = p.get("transpose", 0)
    key_name = p.get("key")
    from music21 import key
    key_obj = render.detect_key(q, transpose) if key_name in ("auto", "", None) else key.Key(key_name)
    spell = render._spell_map(key_obj)
    cum = barmap.cumulative()
    legato = p.get("legato", Fraction(1, 2))
    adv = p.get("adv") or {}
    per_stave = core.assign(q, staves)
    names = p.get("names")
    parts_list, parts = [], []
    for si, (spec, notes) in enumerate(zip(staves, per_stave)):
        pid = f"P{si + 1}"
        pname = (names[si].strip() if names and si < len(names) and names[si].strip() else spec.name)
        parts_list.append(f'<score-part id="{pid}"><part-name>{escape(pname)}</part-name>'
                          f'<part-abbreviation>{escape(render._abbreviation(pname))}</part-abbreviation></score-part>')
        line = core.melodic_line(notes, legato)
        bass = spec.clef != "treble"
        label, prev_len, cur_label = None, None, None
        body = []
        for bar in range(barmap.bar_count):
            b0, b1 = cum[bar], cum[bar + 1]
            length = b1 - b0
            m = f'<measure number="{bar + 1}">'
            lab = (p.get("meter_labels") or {}).get(bar)
            if length != prev_len or lab:
                if lab is None:
                    lab = f"{int(length)}/4" if float(length).is_integer() else f"{int(round(length * 2))}/8"
                cur_label = lab
            attrs = ""
            if bar == 0:
                attrs += f"<divisions>{DIV}</divisions><key><fifths>{int(getattr(key_obj, "sharps", 0) or 0)}</fifths></key>"
            if cur_label and (bar == 0 or length != prev_len or lab):
                num, den = (int(x) for x in cur_label.split("/"))
                attrs += f"<time><beats>{num}</beats><beat-type>{den}</beat-type></time>"
            if bar == 0:
                attrs += "<clef><sign>F</sign><line>4</line></clef>" if bass else "<clef><sign>G</sign><line>2</line></clef>"
            if attrs:
                m += f"<attributes>{attrs}</attributes>"
            prev_len = length
            minfo = render.meter_info(cur_label, length)
            pos, empty = Fraction(0), True
            for s, e, pitches, vel, leg in line:
                if e <= b0 or s >= b1:
                    continue
                empty = False
                seg_s, seg_e = max(s, b0), min(e, b1)
                if seg_s - b0 > pos:
                    m += _rests(seg_s - b0 - pos, spell)
                pieces = render.split_for_meter(seg_s - b0, seg_e - b0, length, *minfo) if adv.get("meter_split", True) else [(seg_s - b0, seg_e - b0)]
                for pi, (pa, pb) in enumerate(pieces):
                    before, after = s < b0 or pi > 0, e > b1 or pi < len(pieces) - 1
                    tie = "continue" if before and after else "stop" if before else "start" if after else None
                    d = pb - pa
                    shape = _shape(d)
                    if shape:
                        m += _note(d, shape, [x + transpose for x in pitches], spell, tie)
                    else:                                  # a length with no single shape: tied pieces
                        parts_ = _pieces(d)
                        for k, dd in enumerate(parts_):
                            t = "start" if k == 0 and not before and (after or len(parts_) > 1) else \
                                "stop" if k == len(parts_) - 1 and not after else "continue"
                            if k == 0 and before:
                                t = "continue" if (after or len(parts_) > 1) else "stop"
                            m += _note(dd, _shape(dd), [x + transpose for x in pitches], spell, t)
                    pos = pb
            if empty or pos == 0:
                m += f'<note><rest measure="yes"/><duration>{int(length * DIV)}</duration></note>'
            elif pos < length:
                m += _rests(length - pos, spell)
            body.append(m + "</measure>")
        parts.append(f'<part id="{pid}">' + "".join(body) + "</part>")
    title = escape(p.get("title") or "Untitled")
    composer = f'<identification><creator type="composer">{escape(p["composer"])}</creator></identification>' if p.get("composer") else ""
    return ('<?xml version="1.0" encoding="UTF-8"?><score-partwise version="3.1"><work><work-title>' + title + "</work-title></work>"
            + composer + "<part-list>" + "".join(parts_list) + "</part-list>" + "".join(parts) + "</score-partwise>")
