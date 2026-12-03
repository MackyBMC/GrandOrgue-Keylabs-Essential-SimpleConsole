"""Engraving job run in a SEPARATE PROCESS by the stave editor.

Quantising, music21 and Verovio are pure CPU work that holds Python's GIL; run in a thread inside the bridge they starve
the bridge's own MIDI threads and the GUI (screens freeze, the controller seems to disconnect). A child process has its
own GIL, so the console stays responsive while a score is engraved.

CHANGELOG
2026-12-03  Fast engrave (v2.1.1-09): with adv["fast"] the MusicXML comes from fast_xml.build_xml instead of music21 (falls back to music21 on any error).
2026-11-29  Fix (v2.0.9-100): note hits were matched to notes using a fixed 120 bpm, so on a file with another tempo clicks missed later notes (worse towards the right) and selected the stave instead; collect_hits now gets the engraved tempo.
2026-11-28  warm_up() imports music21 and engraves one note (it only started Verovio before, and nothing called it); Stave.prewarm_engraver() now starts the engraving process in the background.
2026-10-23  New: moved the engraving off the bridge's process.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import core
import render

PAGE_SIZES = {"A4": (2100, 2970), "Letter": (2159, 2794)}


def run(p, notes, anchors, beats, voice_names, page_wh):
    """Returns the same dict the in-process worker used to produce."""
    try:
        barmap = core.BarMap(list(anchors), list(beats))
        core.STAVE_HOLD = float(p.get("hold", 0.0))
        q = core.quantise(notes, barmap, p["grid"], p["triplets"], p["chord"], legato_gap=p["legato"], bar_grid=p["bar_grid"])
        hidden = {tuple(h) for h in p.get("hidden", [])}
        if hidden:                                           # tracks the user switched off are not engraved
            q = [x for x in q if (x.track, x.ch) not in hidden]
            notes = [n for n in notes if (n.track, n.ch) not in hidden]
        src_key = None
        if p["probe"]:
            k = render.detect_key(q)
            src_key = (k.tonic.pitchClass, f"{k.tonic.name.replace('-', 'b')} {k.mode}")
        staves = core.make_staves(p["kind"], p["split"], p["split2"], p["split3"], p["pedal"], notes, voice_names, organ=p.get("organ"))
        label = p["meter"] if p["meter"] in ("6/8", "12/8", "3/8", "2/2") else None
        xml = None
        if (p.get("adv") or {}).get("fast"):
            try:
                import fast_xml
                xml = fast_xml.build_xml(q, barmap, staves, p)
            except Exception:
                xml = None                                   # anything it cannot write: the music21 path below
        score = None if xml else render.build_score(q, barmap, staves, p["key"], p["title"], p["composer"], p["dynamics"], p["dyn_bias"],
                                   p["legato"], p["tempo_bpm"], {0: label} if label else None, p["transpose"],
                                   p["names"], p["slurs"], p["staccato"], p["final_bar"], p["setters"], p.get("signs"), p.get("adv"), p.get("lyrics"))
        xml = xml or render.musicxml(score)
        render.init_verovio()
        pages = render.svg_pages(xml, page_wh[0], page_wh[1], p["scale"], spacing=p.get("spacing"))
        hits, dims, spaces = render.collect_hits(float(int(round(p["tempo_bpm"]))) if p.get("tempo_bpm") else 120.0)
        return {"q": q, "xml": xml, "pages": pages, "p": p, "src_key": src_key, "hits": hits, "dims": dims, "spaces": spaces}
    except Exception as exc:
        import traceback
        return {"error": f"{exc}", "trace": traceback.format_exc()}


def warm_up():
    """Run once in the engraving process at start-up: import music21, start Verovio and engrave one note, so the first real
    job does not pay for the process start, the imports and Verovio's first render."""
    render.init_verovio()
    try:
        from music21 import note, stream
        part = stream.Part()
        part.append(note.Note("C4", quarterLength=4.0))
        score = stream.Score()
        score.insert(0, part)
        render.svg_pages(render.musicxml(score), 2100, 2970, 40)
    except Exception:
        pass                                       # a failed warm-up only means the first job is slower
    return True
