"""Quantised notes -> MusicXML (music21) -> pages of SVG (Verovio) -> PDF (Qt, done by the GUI).

CHANGELOG
2026-11-29  Sol-fa staves use the doh chosen in the Sol-fa entry (adv["solfa_doh"], in the pitch space of the file; the key transpose is added) instead of always the engraved key (v2.0.9-93).
2026-11-29  Staves with style "solfa" are written as one-line staves with no notes shown: each note carries its tonic sol-fa syllable (held notes a dash), doh from the key (v2.0.9-90).
2026-11-28  build_score: a custom layout's groups (staves.groups: brace / bracket / line / none over a stave range) replace the built-in brace / bracket rules (v2.0.9-89).
2026-11-11  Engraving rules (Gould, "Behind Bars"): notes are split into tied pieces so no note crosses the middle of the bar
            or a beat it may not cross (4/4 half note on beat 2 -> two tied quarters; 6/8 shows its two dotted-quarter beats);
            rests follow the same boundaries (no dotted rests in simple time, none across the half bar); chromatic notes are
            spelled by direction (sharps rising, flats falling) instead of one fixed table; slurs end on the last tied piece.
            adv keys "meter_split" and "ctx_spelling" (both default on) switch the two note-level rules off.
"""

from fractions import Fraction

from core import melodic_line, assign, slur_phrases, split_voices

DYNAMICS = ["ppp", "pp", "p", "mp", "mf", "f", "ff", "fff"]


def velocity_to_level(vel, bias=0):
    """Velocity 1-127 -> index into DYNAMICS; `bias` shifts everything softer (-) or louder (+)."""
    edges = [22, 40, 55, 70, 85, 100, 115]
    level = sum(1 for e in edges if vel >= e)
    return max(0, min(len(DYNAMICS) - 1, level + bias))


def _spell_map(key_obj):
    """pitch class -> pitch name, using the key's own scale spelling and flats/sharps by key signature."""
    from music21 import pitch
    flats = key_obj.sharps < 0
    names = {}
    for p in key_obj.pitches[:7]:
        names[p.pitchClass] = p.name
    for pc in range(12):
        if pc not in names:
            q = pitch.Pitch(pc)
            if flats and q.accidental is not None and q.accidental.name == "sharp":
                q = q.getEnharmonic()
            names[pc] = q.name
    return names


def detect_key(qnotes, transpose=0):
    from music21 import stream, note
    s = stream.Stream()
    for q in qnotes[:600]:
        s.append(note.Note(q.pitch + transpose, quarterLength=max(0.25, float(q.end - q.start))))
    return s.analyze("key")


NOTATABLE = {Fraction(n, d) for n, d in ((6, 1), (4, 1), (3, 1), (2, 1), (3, 2), (1, 1), (3, 4), (1, 2), (3, 8), (1, 4),
                                          (3, 16), (1, 8), (1, 16))}          # lengths one note head can show (plain or dotted), in quarters


def meter_info(label, bar_len):
    """(beat, mid, compound) for a time-signature label such as "4/4" or "6/8": beat length in quarters, the half-bar point
    (None when the bar has no half: 3/4, 6/8, 5/4 ...) and whether the metre is compound (dotted beats)."""
    bar_len = Fraction(bar_len).limit_denominator(96)
    try:
        num, den = (int(x) for x in str(label).split("/"))
    except Exception:
        num, den = max(1, int(bar_len)), 4
    compound = den >= 8 and num % 3 == 0 and num >= 6
    beat = Fraction(12, den) if compound else Fraction(4, den)
    beats = bar_len / beat if beat else 0
    mid = bar_len / 2 if (beats >= 4 and beats % 2 == 0) else None
    return beat, mid, compound


def _bounds(bar_len, beat):
    out, k = [], 1
    while k * beat < bar_len:
        out.append(k * beat)
        k += 1
    return out


def _cut_point(a, b, beat, mid, compound, bounds):
    """Where the note a..b (quarters from the bar line) must be cut so the metre stays readable, or None if it can stand."""
    inside = [p for p in bounds if a < p < b]
    length = b - a

    def prefix():                                       # the longest single note value from a that ends on a boundary
        return next((p for p in sorted(inside, reverse=True) if (p - a) in NOTATABLE), None)
    if compound:                                        # 6/8, 9/8, 12/8: dotted beats stay visible
        if not inside:
            return None
        if mid is not None and a < mid < b and a != 0:
            return mid
        if a % beat == 0 and length % beat == 0 and length in NOTATABLE:
            return None
        return inside[0]
    if a == 0 or (mid is not None and a == mid):        # a note that starts the bar (or its second half) may run on from there
        if length in NOTATABLE:
            return None
        if mid is not None and a < mid < b and (mid - a) in NOTATABLE:
            return mid
        return prefix() or (inside[0] if inside else None)
    if mid is not None and a < mid < b:                 # the imaginary barline in the middle of the bar
        return mid
    if a % beat == 0:
        return None if length in NOTATABLE else (prefix() or (inside[0] if inside else None))
    if not inside:
        return None
    if length <= beat and length in NOTATABLE:          # a short syncopated note may cross one beat
        return None
    return inside[0]


def split_for_meter(a, b, bar_len, beat, mid, compound):
    """Note a..b inside one bar (quarters from the bar line) -> [(a, b), ...] tied pieces that obey the metre."""
    a, b = Fraction(a).limit_denominator(96), Fraction(b).limit_denominator(96)
    if a >= b or a.denominator % 3 == 0 or b.denominator % 3 == 0:      # tuplets: left to the notation library
        return [(a, b)]
    bounds = _bounds(Fraction(bar_len).limit_denominator(96), beat)
    pieces = []
    while a < b:
        cut = _cut_point(a, b, beat, mid, compound, bounds)
        if cut is None or not a < cut < b:
            pieces.append((a, b))
            break
        pieces.append((a, cut))
        a = cut
    return pieces


SHARP_NAMES = {1: "C#", 3: "D#", 6: "F#", 8: "G#", 10: "A#"}
FLAT_NAMES = {1: "D-", 3: "E-", 6: "G-", 8: "A-", 10: "B-"}


def contextual_spellings(line, diatonic, transpose=0):
    """{(event index, midi note): pitch name} for the chromatic notes of one melodic line: a note that moves on by a semitone
    up is a sharp, one that moves on down is a flat (a note with no semitone neighbour keeps the key's own spelling)."""
    tops = [max(ev[2]) + transpose for ev in line]
    out = {}
    for i, ev in enumerate(line):
        cur = tops[i]
        if len(ev[2]) != 1 or cur % 12 in diatonic or cur % 12 not in (1, 3, 6, 8, 10):
            continue
        if i + 1 < len(tops) and abs(tops[i + 1] - cur) == 1:
            up = tops[i + 1] > cur
        elif i > 0 and abs(cur - tops[i - 1]) == 1:
            up = tops[i - 1] < cur
        else:
            continue
        out[(i, ev[2][0])] = (SHARP_NAMES if up else FLAT_NAMES)[cur % 12]
    return out


def fill_rests(container, length, hidden=False, meter=None):
    """Beat-aligned rests for every gap (engraver's rule): a rest never straddles a beat it does not start on, half rests only
    on beats 1 and 3, none crosses the middle of the bar, dotted rests only in compound time (6/8 ...), an empty bar is one
    whole-bar rest. hidden=True for a secondary voice (rests not printed). meter = meter_info(...) of the bar."""
    from music21 import note as m21note
    beat, mid, compound = meter or meter_info(None, length)
    limits = ([mid] if mid is not None else []) + (_bounds(Fraction(length).limit_denominator(96), beat) if compound else [])
    occupied = sorted((Fraction(float(x.offset)).limit_denominator(96),
                       Fraction(float(x.offset + x.quarterLength)).limit_denominator(96))
                      for x in container if isinstance(x, (m21note.Note, m21note.Rest)) or hasattr(x, "pitches"))
    total = Fraction(length).limit_denominator(96)
    gaps, pos = [], Fraction(0)
    for a, b in occupied:
        if a > pos:
            gaps.append((pos, a))
        pos = max(pos, b)
    if pos < total:
        gaps.append((pos, total))
    sizes = [Fraction(4), Fraction(2), Fraction(1), Fraction(1, 2), Fraction(1, 4), Fraction(1, 8), Fraction(1, 16)]
    dotted = [Fraction(3), Fraction(3, 2), Fraction(3, 4)] if compound else []

    def fits(o, d):                                      # aligned to its own size and not across the half bar / a compound beat
        return o % d == 0 and (o == 0 and d == total or not any(o < p < o + d for p in limits))
    for a, b in gaps:
        if hidden is False and a == 0 and b == total and not occupied:
            r = m21note.Rest(quarterLength=float(total))
            r.fullMeasure = True
            container.insert(0, r)
            continue
        o = a
        while o < b:
            left = b - o
            pick = next((d for d in dotted if d <= left and fits(o, d)), None)
            if pick is None:
                pick = next((d for d in sizes if d <= left and fits(o, d)), None)
            if pick is None:
                pick = left
            r = m21note.Rest(quarterLength=float(pick))
            if hidden:
                r.style.hideObjectOnPrint = True
            container.insert(float(o), r)
            o += pick


def build_score(qnotes, barmap, staves, key_name="auto", title="", composer="", dynamics=True, dyn_bias=0,
                legato_gap=Fraction(1, 2), tempo_bpm=None, time_sigs=None, transpose=0, names=None, slurs=True,
                staccato=False, final_bar=True, setters=None, signs=None, adv=None, lyrics=None):
    """signs: {(pitch, start beat): "toe" | "heel"} pedal marks (organ staves, written above the note).
    Organ conventions applied: curly brace over the two manuals + one bracket over all staves (choir: one bracket),
    "Manual I / Manual II / Pedal" names (short names on later systems), pedal always bass clef, "Ped. tacet" over a pedal
    rest of 4 bars or more, ties across bar lines for sustained notes.
    setters: {bar_index: "012 Name"} organ setter changes, printed above the first stave.
    time_sigs: optional {bar_index: "6/8"} labels (display only; bar length comes from the bar map)."""
    from music21 import (stream, note, chord, meter, key, clef, tempo, dynamics as dyn, tie, metadata, layout, pitch, bar,
                         spanner, articulations)
    from music21 import bar as bar_module
    time_sigs = time_sigs or {}
    adv = adv or {}                       # advanced organ notation: {"multirest": N bars (0 = off), "clef_switch", "rehearsal"}
    key_obj = detect_key(qnotes, transpose) if key_name in ("auto", "", None) else key.Key(key_name)
    spell = _spell_map(key_obj)
    diatonic = {p.pitchClass for p in key_obj.pitches[:7]}
    cum = barmap.cumulative()
    per_stave = assign(qnotes, staves)
    score = stream.Score()
    score.insert(0, metadata.Metadata())
    score.metadata.title = title or "Untitled"
    if composer:
        score.metadata.composer = composer
    if adv.get("arranger"):
        score.metadata.addContributor(metadata.Contributor(role="arranger", name=adv["arranger"]))
    parts = []
    for si, (spec, notes) in enumerate(zip(staves, per_stave)):
        part = stream.Part()
        part.partName = (names[si].strip() if names and si < len(names) and names[si].strip() else spec.name)
        part.partAbbreviation = _abbreviation(part.partName)
        is_pedal = spec.name.casefold().startswith("pedal")
        empty_bars = []
        in_bass = spec.clef != "treble"
        voices = split_voices(notes, int(adv.get("max_voices", 2))) if adv.get("voices") else [notes]      # overlapping lines -> separate voices (stems up / down)
        lines = [melodic_line(v, legato_gap) for v in voices]
        line = lines[0]
        last_level = None
        previous_ts = None
        cur_label = None
        phrases = slur_phrases(line) if slurs else []
        element_of, last_of = {}, {}                       # event -> its first / last (tied) piece
        spelled = [contextual_spellings(ln_, diatonic, transpose) if adv.get("ctx_spelling", True) else {} for ln_ in lines]
        for bar in range(barmap.bar_count):
            b0, b1 = cum[bar], cum[bar + 1]
            measure = stream.Measure(number=bar + 1)
            if adv.get("clef_switch") and spec.clef == "treble" and not is_pedal:       # manual staves: bass clef when low
                inside = [m_ + transpose for ln_ in lines for s_, e_, ps_, *_r in ln_ if not (e_ <= b0 or s_ >= b1) for m_ in ps_]
                if inside:
                    want_bass = max(inside) <= 59 or (min(inside) < 43 and max(inside) <= 64)
                    want_treble = max(inside) >= 64 and not (min(inside) < 43 and max(inside) <= 64)
                    if want_bass and not in_bass:
                        in_bass = True
                        if bar > 0:
                            measure.insert(0, clef.BassClef())
                        else:
                            pass                          # bar 1: the opening clef below is already bass
                    elif want_treble and in_bass:
                        in_bass = False
                        measure.insert(0, clef.TrebleClef())
            if bar == 0:
                measure.insert(0, clef.TrebleClef() if (spec.clef == "treble" and not in_bass) else clef.BassClef())
                measure.insert(0, key_obj)
                if si == 0 and tempo_bpm:
                    measure.insert(0, tempo.MetronomeMark(number=int(round(tempo_bpm))))
            if si == 0 and adv.get("divisions") and bar in adv["divisions"]:       # division / coupler labels (Great, Swell, II/I ...)
                from music21 import expressions
                label = expressions.TextExpression(adv["divisions"][bar])
                label.style.fontWeight = "bold"
                label.placement = "above"
                measure.insert(0, label)
            if si == 0 and setters and bar in setters:
                from music21 import expressions
                measure.insert(0, expressions.TextExpression(setters[bar]))
            length = float(b1 - b0)
            label = time_sigs.get(bar)
            if label is None and length != previous_ts:
                num = length
                label = f"{int(num)}/4" if float(num).is_integer() else f"{int(round(num * 2))}/8"
            if label and (bar == 0 or length != previous_ts or bar in time_sigs):
                measure.insert(0, meter.TimeSignature(label))
                cur_label = label
            previous_ts = length
            minfo = meter_info(cur_label, b1 - b0)
            bar_vels = []
            for vi, vline in enumerate(lines):
                target = measure if len(lines) == 1 else stream.Voice()
                for ei, (s, e, pitches, vel, legato) in enumerate(vline):
                    if e <= b0 or s >= b1:
                        continue
                    seg_s, seg_e = max(s, b0), min(e, b1)
                    if adv.get("meter_split", True):            # tied pieces that keep the metre visible (no note across the half bar)
                        pieces = split_for_meter(seg_s - b0, seg_e - b0, b1 - b0, *minfo)
                    else:
                        pieces = [(seg_s - b0, seg_e - b0)]
                    for pi, (pa, pb) in enumerate(pieces):
                        pitch_objs = []
                        for midi0 in pitches:
                            midi = midi0 + transpose
                            p_obj = pitch.Pitch(spelled[vi].get((ei, midi0)) or spell[midi % 12])
                            alter = int(p_obj.accidental.alter) if p_obj.accidental is not None else 0
                            p_obj.octave = (midi - alter) // 12 - 1          # B#3 = MIDI 60, Cb5 = MIDI 71
                            pitch_objs.append(p_obj)
                        el = note.Note(pitch_objs[0]) if len(pitch_objs) == 1 else chord.Chord(pitch_objs)
                        el.quarterLength = float(pb - pa)
                        if len(lines) > 1:                          # voice 1 / 3 stems up, voice 2 / 4 stems down
                            el.stemDirection = "up" if vi % 2 == 0 else "down"
                        before = s < b0 or pi > 0
                        after = e > b1 or pi < len(pieces) - 1
                        kind = "continue" if before and after else "stop" if before else "start" if after else None
                        if kind:
                            for n in (el.notes if hasattr(el, "notes") else [el]):
                                n.tie = tie.Tie(kind)
                        if vi == 0:
                            last_of[ei] = el
                        if s >= b0 and pi == 0:
                            sign = next((signs.get((int(m_), round(float(s), 3))) for m_ in pitches
                                         if signs and signs.get((int(m_), round(float(s), 3)))), None) if signs else None
                            if sign:                                  # Verovio draws no organ toe/heel articulation: print the sign as text
                                from music21 import expressions
                                mark = expressions.TextExpression(sign[2:] if sign.startswith("f:") else {"toe": "^", "heel": "U", "slide": "<"}.get(sign, "U"))
                                mark.placement = "above"
                                measure.insert(float(pa), mark)
                            if vi == 0:
                                bar_vels.append(vel)
                                element_of[ei] = el
                            if staccato and legato < 0.5 and (e - s) <= 1 and ei + 1 < len(vline):
                                el.articulations.append(articulations.Staccato())
                        target.insert(float(pa), el)
                if adv.get("tidy_rests", True):
                    fill_rests(target, float(length), hidden=vi > 0, meter=minfo)
                if len(lines) > 1 and any(isinstance(x, (note.Note, chord.Chord)) for x in target):   # a silent 2nd voice is left out of the bar
                    target.id = str(vi + 1)
                    measure.insert(0, target)
            if dynamics and si == 0 and bar_vels:
                level = velocity_to_level(sum(bar_vels) // len(bar_vels), dyn_bias)
                if last_level is None or abs(level - last_level) >= 2 or (level != last_level and bar % 8 == 0):
                    measure.insert(0, dyn.Dynamic(DYNAMICS[level]))
                    last_level = level
            if not any(not (e <= b0 or s >= b1) for ln_ in lines for s, e, *_ in ln_):
                empty_bars.append(bar)
            if not adv.get("tidy_rests", True):
                measure.makeRests(fillGaps=True, timeRangeFromBarDuration=True, inPlace=True)
            elif len(lines) > 1 and not any(isinstance(x, stream.Voice) for x in measure):
                fill_rests(measure, float(length), meter=minfo)             # only the main voice has notes here: ordinary rests
            if final_bar and bar == barmap.bar_count - 1:
                measure.rightBarline = bar_module.Barline("final")
            part.append(measure)
        if is_pedal:                                       # "Ped. tacet" over each pedal rest of 4 or more bars
            from music21 import expressions
            run = []
            for bar in empty_bars + [None]:
                if bar is not None and (not run or bar == run[-1] + 1):
                    run.append(bar)
                    continue
                if len(run) >= 4:
                    tacet = expressions.TextExpression("Ped. tacet")
                    tacet.placement = "above"
                    part.measure(run[0] + 1).insert(0, tacet)
                run = [bar] if bar is not None else []
        part.empty_set = set(empty_bars)
        for run in phrases:
            members = [element_of[i] for i in run if i in element_of]
            if len(members) >= 2 and run[-1] in last_of and members[-1] is element_of.get(run[-1]):
                members[-1] = last_of[run[-1]]                     # the slur ends on the last piece of a tied note
            if len(members) >= 2:
                part.insert(0, spanner.Slur(members))
        if lyrics:
            verses = lyrics.get(str(si)) or lyrics.get("all")
            if verses:
                _attach_lyrics(element_of, verses)
        if getattr(spec, "style", "") == "solfa":
            _solfa_part(part, key_obj, adv.get("solfa_doh"), transpose)
        parts.append(part)
    for part in parts:
        score.insert(0, part)
    if adv.get("multirest") and parts:                    # a multi-measure rest only where EVERY stave is silent
        common = sorted(set.intersection(*[pt.empty_set for pt in parts]))
        need, run, runs = int(adv["multirest"]), [], []
        for bar in common + [None]:
            if bar is not None and (not run or bar == run[-1] + 1):
                run.append(bar)
                continue
            if len(run) >= need:
                runs.append((run[0] + 1, len(run)))
            run = [bar] if bar is not None else []
        for pt in parts:
            pt.multi_rests = runs
    if adv.get("rehearsal") and parts:
        from music21 import expressions
        note_ = expressions.TextExpression("Organ (for rehearsal only)")
        note_.placement = "above"
        note_.style.fontStyle = "italic"
        first = next((pt for pt, sp in zip(parts, staves) if not sp.name.casefold().startswith("pedal")), parts[0])
        first.measure(1).insert(0, note_)
    score.multi_rest_parts = [getattr(pt, "multi_rests", []) for pt in parts]
    organ_like = len(parts) == 3 and staves[2].name.casefold().startswith("pedal")
    custom_groups = getattr(staves, "groups", None)
    if custom_groups is not None:                        # a layout you built: its own groups, narrowest first so the outer bracket encloses them
        for g in sorted(custom_groups, key=lambda g: g["to"] - g["from"]):
            span = parts[g["from"]:g["to"] + 1]
            if g["symbol"] != "none" and len(span) > 1:
                score.insert(0, layout.StaffGroup(span, name="", symbol=g["symbol"], barTogether=True))
    elif organ_like:                                       # { Manual I / Manual II }  [ + Pedal ]
        score.insert(0, layout.StaffGroup(parts[:2], name="", symbol="brace", barTogether=True))
        score.insert(0, layout.StaffGroup(parts, name="", symbol="bracket", barTogether=True))
    elif len(parts) > 1:
        score.insert(0, layout.StaffGroup(parts, name="", symbol="brace" if len(parts) == 2 else "bracket",
                                          barTogether=True))
    return score


def parse_words(text):
    """Words typed under a voice -> one entry per note: (syllable, "single" | "begin" | "middle" | "end"), or None to skip a
    note (type _ for a note that carries no new syllable, e.g. the 2nd note of a melisma). Hyphens split a word into
    syllables:  "Je-su, thy blood"  or  "Je - su, thy blood"."""
    import re
    text = re.sub(r"\s+-\s+", "-", text.replace("\n", " ").strip())
    out = []
    for word in text.split():
        if word in ("_", "__"):
            out.append(None)
            continue
        parts = [p for p in word.split("-") if p]
        for i, part in enumerate(parts):
            if len(parts) == 1:
                out.append((part, "single"))
            else:
                out.append((part, "begin" if i == 0 else "end" if i == len(parts) - 1 else "middle"))
    return out


def _solfa_part(part, key_obj, doh_override=None, transpose=0):
    """Turn a built part into a tonic sol-fa line: one staff line, no clef / key / dynamics / slurs, no visible notes or stems; every
    note carries its syllable as text (a tied continuation a dash), aligned with the other staves."""
    from music21 import clef, dynamics as dyn, expressions, key, layout, note, pitch, spanner
    import solfa
    doh_pc = solfa.doh_for(key_obj.tonic.pitchClass, key_obj.mode == "minor")
    if doh_override is not None:
        doh_pc = (int(doh_override) + int(transpose)) % 12
    ref = solfa._doh_near_middle(doh_pc)
    for cls in (spanner.Spanner, dyn.Dynamic, key.KeySignature, clef.Clef):
        for obj in list(part.recurse().getElementsByClass(cls)):
            site = obj.activeSite
            if site is not None:
                site.remove(obj)
    for el in list(part.recurse().notes):
        top = max(p_.midi for p_ in el.pitches)
        held = el.tie is not None and el.tie.type in ("stop", "continue")
        text = "\u2013" if held else solfa.plain(top, doh_pc, ref)
        for ly in list(el.lyrics):
            el.lyrics.remove(ly)
        if isinstance(el, note.Note):
            el.pitch = pitch.Pitch("E4")
            el.notehead = "none"
        else:
            el.pitches = [pitch.Pitch("E4")]
            for n_ in el.notes:
                n_.notehead = "none"
        el.stemDirection = "noStem"
        el.addLyric(text)
    for rest in part.recurse().getElementsByClass(note.Rest):
        rest.style.hideObjectOnPrint = True
    first = part.getElementsByClass("Measure").first()
    if first is not None:
        first.insert(0, clef.NoClef())
        first.insert(0, layout.StaffLayout(staffLines=1))
        doh_name = ("C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B")[doh_pc]
        label = expressions.TextExpression(f"Doh = {doh_name}")
        setattr(label, "placement", "above")
        first.insert(0, label)


def _attach_lyrics(element_of, verses):
    """Put each verse's syllables on the notes of one stave, in time order (chords carry one syllable)."""
    from music21 import note as _note
    ordered = [element_of[k] for k in sorted(element_of)]
    for number, text in enumerate(verses, 1):
        tokens = parse_words(text or "")
        for el, tok in zip(ordered, tokens):
            if tok is None:
                continue
            word, kind = tok
            label = {"single": word, "begin": word + "-", "middle": "-" + word + "-", "end": "-" + word}[kind]
            el.addLyric(label, lyricNumber=number)


def _abbreviation(name):
    """Short stave name for the second and later systems: Manual I -> Man. I, Pedal -> Ped."""
    low = name.casefold()
    if low.startswith("manual"):
        return "Man." + name[len("manual"):]
    if low.startswith("pedal"):
        return "Ped."
    return name[:4] + ("." if len(name) > 4 else "")


def musicxml(score):
    from music21.musicxml.m21ToXml import GeneralObjectExporter
    xml = GeneralObjectExporter(score).parse().decode("utf-8")
    xml = _add_credits(xml, score)
    runs = getattr(score, "multi_rest_parts", None)
    if runs and any(runs):
        xml = _add_multirests(xml, runs)
    return xml


def _add_credits(xml, score):
    """Title centred, composer and arranger right-aligned under it (Verovio only prints the title from the metadata)."""
    from xml.sax.saxutils import escape
    md = score.metadata
    title = (md.title or "") if md is not None else ""
    composer = (md.composer or "") if md is not None else ""
    arranger = ""
    try:
        arranger = next((c.name for c in md.contributors if c.role == "arranger"), "")
    except Exception:
        pass
    parts = []
    if title and title != "Untitled":
        parts.append(("title", "center", 1500, 22, title))
    if composer:
        parts.append(("composer", "right", 1450, 12, composer))
    if arranger:
        parts.append(("arranger", "right", 1420, 11, "arr. " + arranger))
    if not parts or "<part-list>" not in xml:
        return xml
    credits = "".join(f'<credit page="1"><credit-type>{kind}</credit-type><credit-words default-x="{600 if align == "center" else 1100}" '
                      f'default-y="{y}" justify="{align}" halign="{align}" valign="top" font-size="{size}">{escape(text)}</credit-words></credit>'
                      for kind, align, y, size, text in parts)
    return xml.replace("<part-list>", credits + "<part-list>", 1)


def _add_multirests(xml, runs):
    """MusicXML <measure-style><multiple-rest> on the first bar of each long rest, per part (Verovio then draws one
    multi-measure rest with the bar count over it)."""
    import re
    chunks = re.split(r'(?=<part id=")', xml)
    out, part_no = [], -1
    for chunk in chunks:
        if chunk.startswith('<part id="'):
            part_no += 1
            for first, count in runs[part_no] if part_no < len(runs) else []:
                m = re.search(rf'<measure [^>]*number="{first}"[^>]*>', chunk)
                if not m:
                    continue
                style = f"<measure-style><multiple-rest>{count}</multiple-rest></measure-style>"
                end = chunk.find("</measure>", m.end())
                body = chunk[m.end():end]
                if "</attributes>" in body:
                    body = body.replace("</attributes>", style + "</attributes>", 1)
                else:
                    body = f"<attributes>{style}</attributes>" + body
                chunk = chunk[:m.end()] + body + chunk[end:]
        out.append(chunk)
    return "".join(out)


_TOOLKIT = None


def init_verovio():
    """Create the Verovio toolkit on the MAIN thread: built on a worker thread it cannot find its fonts."""
    global _TOOLKIT
    if _TOOLKIT is None:
        import verovio
        _TOOLKIT = verovio.toolkit()
    return _TOOLKIT


def svg_pages(xml, page_width=2100, page_height=2970, scale=40, breaks="auto", spacing=None):
    tk = init_verovio()
    tk.setOptions({**(spacing or {}), "pageWidth": page_width, "pageHeight": page_height, "scale": scale, "adjustPageHeight": False,
                   "breaks": breaks, "condense": "none", "footer": "none", "header": "auto", "pageMarginLeft": 80, "pageMarginRight": 80,
                   "pageMarginTop": 80, "pageMarginBottom": 80, "svgViewBox": True, "svgBoundingBoxes": False})
    if not tk.loadData(xml):
        raise ValueError("Verovio could not read the score")
    return [flatten_svg(tk.renderToSVG(i + 1)) for i in range(tk.getPageCount())]


def staff_bands(svg):
    """Every staff of a flattened page: [{"sys", "idx" (position in its system), "x0", "x1", "y0", "y1"}] in the page's outer units."""
    import re
    kk = re.search(r'class="definition-scale" transform="scale\(([\d.]+)\)"', svg)
    k = float(kk.group(1)) if kk else 1.0
    margin = re.search(r'class="page-margin"[^>]*transform="translate\(([-\d.]+),\s*([-\d.]+)\)', svg)
    ox, oy = (float(margin.group(1)), float(margin.group(2))) if margin else (0.0, 0.0)
    systems = [m.start() for m in re.finditer(r'class="system"', svg)]
    out, counts = [], {}
    for m in re.finditer(r'class="staff"[^>]*>((?:\s*<path d="M[\d.]+ [\d.]+ L[\d.]+ [\d.]+"[^>]*/>){5})', svg):
        lines = re.findall(r'M([\d.]+) ([\d.]+) L([\d.]+)', m.group(1))
        ys = [float(l[1]) for l in lines]
        sys_i = max(0, sum(1 for st in systems if st < m.start()) - 1)
        idx = counts.get(sys_i, 0)
        counts[sys_i] = idx + 1
        out.append({"sys": sys_i, "idx": idx, "x0": (float(lines[0][0]) + ox) * k, "x1": (float(lines[0][2]) + ox) * k,
                    "y0": (min(ys) + oy) * k, "y1": (max(ys) + oy) * k})
    return out


def flatten_svg(svg):
    """Verovio nests an <svg class="definition-scale"> inside the page <svg>. Qt's SVG renderer (SVG Tiny) skips nested
    svg elements and would draw a blank page, so turn the inner one into a scaled <g>."""
    import re
    _seen = [0]

    def _header(m):                                  # header lines: Qt ignores nested tspans, x / y on them and text-anchor -> one plain <text>
        body = m.group(1)
        pos = re.search(r'<tspan[^>]*\bx="([-\d.]+)"[^>]*\by="([-\d.]+)"([^>]*)>', body)
        inner = re.findall(r'<tspan[^>]*font-size="([\d.]+)px"[^>]*>([^<]*)</tspan>', body)
        if not pos or not inner:
            return m.group(0)
        x, y = float(pos.group(1)), float(pos.group(2))
        size = float(inner[-1][0])
        if _seen[0] == 0 and "title" in body.lower() or _seen[0] == 0:
            size *= 1.6                              # the first header line is the title
        _seen[0] += 1
        text = "".join(t.strip() for _f, t in inner)
        width = len(text) * size * 0.5
        anchor = re.search(r'text-anchor="(middle|end)"', pos.group(0))
        if anchor:
            x -= width / 2 if anchor.group(1) == "middle" else width
        return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:.0f}px">{text}</text>'
    svg = re.sub(r'<text font-size="0px">(.*?)</text>', _header, svg, flags=re.S)
    svg = svg.replace("font-size=\"0px\"", "font-size=\"1px\"").replace("currentColor", "#000000").replace("\u2013", "-").replace("\u2014", "-")   # Qt shows UTF-8 dashes (page numbers) as mojibake
    svg = re.sub(r'<(path|line|polyline|polygon|rect)(?![^>]*\bstroke=)([^>]*?)\bstroke-width=', r'<\1\2stroke="#000000" stroke-width=', svg)      # Qt draws currentColor strokes (staff lines, stems, ties) as nothing
    outer = re.search(r'<svg[^>]*viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
    inner = re.search(r'<svg class="definition-scale"([^>]*)viewBox="0 0 ([\d.]+) ([\d.]+)"[^>]*>', svg)
    if not outer or not inner:
        return svg
    svg = re.sub(r"<title[^>]*>.*?</title>", "", svg, flags=re.S)       # Qt cannot place <title> inside <tspan>
    k = float(outer.group(1)) / float(inner.group(2))
    svg = svg.replace(inner.group(0), f'<g class="definition-scale" transform="scale({k})"{inner.group(1)}>', 1)
    cut = svg.rfind("</svg>", 0, svg.rfind("</svg>"))
    svg = svg[:cut] + "</g>" + svg[cut + len("</svg>"):] if cut > 0 else svg
    return _flatten_tspans(svg)


def _flatten_tspans(svg):
    """Qt draws <tspan> only directly inside <text>. Verovio nests them 3 deep (titles, composer): collapse each
    <text> to one tspan per leaf, keeping the outer position/anchor and the leaf font size."""
    import re
    import xml.etree.ElementTree as ET
    ns = "{http://www.w3.org/2000/svg}"
    if "<tspan" not in svg:
        return svg
    ET.register_namespace("", "http://www.w3.org/2000/svg")
    ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
    root = ET.fromstring(svg)
    for text in root.iter(ns + "text"):
        kids = [k for k in text if k.tag == ns + "tspan"]
        if not any(len(list(k.iter(ns + "tspan"))) > 1 for k in kids):
            continue
        leaves = []

        def walk(el, inherited):
            attrs = dict(inherited)
            for key in ("x", "y", "text-anchor"):
                if key in el.attrib:
                    attrs[key] = el.attrib[key]
            children = [c for c in el if c.tag == ns + "tspan"]
            if not children:
                if (el.text or "").strip():
                    leaves.append((attrs, el))
                return
            for c in children:
                walk(c, attrs)
        for k in kids:
            walk(k, {})
        for k in kids:
            text.remove(k)
        for attrs, leaf in leaves:
            new = ET.SubElement(text, ns + "tspan", {a: attrs[a] for a in attrs})
            if "font-size" in leaf.attrib:
                new.set("font-size", leaf.attrib["font-size"])
            new.text = leaf.text
    return ET.tostring(root, encoding="unicode")


def highlight_measure(svg, index, colour="#e02020"):
    """Return the page SVG with measure number `index` (0-based on this page) drawn in red: the playback indicator."""
    import re
    starts = [m.start() for m in re.finditer(r'<g [^>]*class="measure"', svg)]
    if index >= len(starts):
        return svg
    a, depth, end = starts[index], 0, None
    for m in re.finditer(r"<g\b[^>]*?/>|<g\b|</g>", svg[a:]):
        if m.group(0).endswith("/>"):          # self-closing group: no depth change (it unbalanced the count before)
            continue
        depth += 1 if m.group(0) == "<g" else -1
        if depth == 0:
            end = a + m.end()
            break
    if end is None:
        return svg
    part = svg[a:end].replace('stroke="#000000"', f'stroke="{colour}"')
    part = part.replace('class="measure"', f'class="measure" fill="{colour}"', 1)
    return svg[:a] + part + svg[end:]


def collect_hits(bpm):
    """Clickable note heads of the pages just engraved by svg_pages: per page a list of
    (x, y, pitch, beat, element id) in the page's outer SVG units, plus (width, height) of each page.
    The toolkit still holds the last score, so each page is asked for its raw SVG again."""
    import re
    tk = init_verovio()
    pages, dims, spaces = [], [], []
    try:
        tk.renderToTimemap()                       # builds the MIDI timemap getMIDIValuesForElement reads
    except Exception:
        pass
    for i in range(tk.getPageCount()):
        svg = tk.renderToSVG(i + 1)
        outer = re.search(r'<svg[^>]*viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
        inner = re.search(r'<svg class="definition-scale"[^>]*viewBox="0 0 ([\d.]+) ([\d.]+)"', svg)
        if not outer or not inner:
            pages.append([])
            dims.append((1.0, 1.0))
            spaces.append(18.0)
            continue
        k = float(outer.group(1)) / float(inner.group(1))        # same factor flatten_svg scales the page by
        dims.append((float(outer.group(1)), float(outer.group(2))))
        lines = re.search(r'class="staff"[^>]*>\s*((?:<path d="M[\d.]+ ([\d.]+) L[^"]*"[^>]*/>\s*){2})', svg)
        ys = [float(y) for y in re.findall(r'<path d="M[\d.]+ ([\d.]+) L', lines.group(1))] if lines else []
        spaces.append(abs(ys[1] - ys[0]) * k if len(ys) == 2 else 18.0)       # one staff space in the page's outer units
        half = 0.59 * (abs(ys[1] - ys[0]) if len(ys) == 2 else 18.0 / k)       # origin of the head glyph is its left edge: use its centre
        hits = []
        margin = re.search(r'class="page-margin"[^>]*transform="translate\(([-\d.]+),\s*([-\d.]+)\)', svg)
        ox, oy = (float(margin.group(1)), float(margin.group(2))) if margin else (0.0, 0.0)    # the page margin shifts everything
        for m in re.finditer(r'<g id="([^"]+)" class="note">', svg):
            head = re.search(r'class="notehead">\s*<use [^>]*transform="translate\(([-\d.]+),\s*([-\d.]+)\)', svg[m.end():m.end() + 3000])
            if not head:
                continue
            try:
                midi = tk.getMIDIValuesForElement(m.group(1))
                beat = midi["time"] / 1000.0 * bpm / 60.0 if bpm else 0.0
                hits.append(((float(head.group(1)) + ox + half) * k, (float(head.group(2)) + oy) * k, int(midi["pitch"]), beat, m.group(1)))
            except Exception:
                continue
        pages.append(hits)
    return pages, dims, spaces
