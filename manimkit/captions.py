"""Subtitles burned into the picture, and the same text as SRT.

One short phrase stays in place at the bottom while the voice speaks it, and
only the word being spoken changes from the second color (gray_light) to the
color of what matters right now (yellow). Long sentences are split by width,
preferably after a comma near the middle; [captions] splits names fixed split
points for single sentences ({ 13 = [6] }: before word 6 of sentence 13).

The player gets no track of its own, so the subtitles show once, and the SRT is
kept beside the film for reuse.
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import ImageFont

from .project import Clip

STYLE = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Caption,{font},{size},{text},{text},{edge},{edge},-1,0,0,0,100,100,0,0,1,1,0,2,80,80,{margin},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""


def ass_color(rgb: str, alpha: str = "00") -> str:
    """#RRGGBB as ASS &HAABBGGRR."""
    r, g, b = rgb.lstrip("#")[0:2], rgb.lstrip("#")[2:4], rgb.lstrip("#")[4:6]
    return f"&H{alpha}{b}{g}{r}".upper()


def clock(t: int) -> str:
    m, s = divmod(t, 6000)
    return f"0:{m:02}:{s // 100:02}.{s % 100:02}"


def stamp(t: float) -> str:
    m, s = divmod(round(t * 1000), 60000)
    return f"00:{m:02}:{s // 1000:02},{s % 1000:03}"


def phrases(cues, words, measure, width=1500, splits=None):
    """The phrases shown one after the other: [(word, start, end), …] in video seconds."""
    splits = {int(k): v for k, v in (splits or {}).items()}

    def split(items):
        if measure(items) <= width or len(items) < 2:
            return [items]

        def cost(k):
            balance = abs(measure(items[:k]) - measure(items[k:]))
            return balance - (250 if items[k - 1][0].endswith(",") else 0)
        k = min(range(1, len(items)), key=cost)
        return split(items[:k]) + split(items[k:])

    out = []
    for i, sentence in enumerate(words):
        timed = [(w, cues[i] + s, cues[i] + e) for w, s, e in sentence]
        if i in splits:
            divs = [0, *splits[i], len(timed)]
            for lo, hi in zip(divs, divs[1:]):
                if measure(timed[lo:hi]) > width + 200:
                    raise SystemExit(f"sentence {i}: the phrase from word {lo} is too wide for one line")
                out.append(timed[lo:hi])
        else:
            out += split(timed)
    return out


def events(cues, words, measure, highlight, width=1500, splits=None):
    """Dialogue events (start, end, text) in hundredths of a second."""
    out = []
    shown = phrases(cues, words, measure, width, splits)

    def event(start, end, items, k):
        if end <= start:
            return
        assert not out or start >= out[-1][1], "subtitle events overlap"
        text = " ".join((r"{\1c" + highlight + "&}" + w[0] + r"{\rCaption}") if j == k else w[0] for j, w in enumerate(items))
        out.append((start, end, text))

    for j, items in enumerate(shown):
        boundary = shown[j + 1][0][1] if j + 1 < len(shown) else cues[-1]
        for k, (_, s, e) in enumerate(items):
            last = k == len(items) - 1
            next_start = boundary if last else items[k + 1][1]
            end = min(e + .05, next_start) if last else next_start
            t0, t1 = round(s * 100), round(end * 100)
            if t1 - t0 < 4:
                raise SystemExit(f"the word {items[k][0]!r} at {s:.2f} s is shorter than 40 ms on screen")
            event(t0, t1, items, k)
            if last:
                tail = min(boundary, max(items[0][1] + .94, e + .22))
                event(t1, round(tail * 100), items, -1)
    return shown, out


def write(clip: Clip, lang: str):
    """captions.ass (burned in) and <id>.<lang>.srt (kept for reuse) in build/<lang>/."""
    out = clip.build(lang)
    cues = json.loads((out / "cues.json").read_text())
    words = json.loads((out / "words.json").read_text(encoding="utf-8"))
    style = clip.style
    c = clip.table("captions", lang)
    size = int(c.get("size", 44))
    font = ImageFont.truetype(c.get("font_file", "arialbd.ttf"), size)

    def measure(items):
        return font.getlength(" ".join(w[0] for w in items))

    shown, evs = events(cues, words, measure, ass_color(c.get("highlight", style.yellow), ""),
                        int(c.get("width", 1500)), c.get("splits"))
    head = STYLE.format(font=style.text_font, size=size, text=ass_color(c.get("text", style.gray_light)),
                        edge=ass_color(c.get("edge", style.background)), margin=int(c.get("margin", 48)))
    (out / "captions.ass").write_text(head + "".join(f"Dialogue: 0,{clock(s)},{clock(e)},Caption,,0,0,0,,{t}\n" for s, e, t in evs),
                                      encoding="utf-8-sig")
    srt = []
    for i, (sentence, ws) in enumerate(zip(clip.script(lang), words)):
        text = sentence.text
        if len(text) > 42:
            j = min((k for k, ch in enumerate(text) if ch == " "), key=lambda k: abs(k - len(text) / 2))
            text = text[:j] + "\n" + text[j + 1:]
        end = min(cues[i + 1] - .02, max(cues[i] + 1.2, cues[i] + ws[-1][2] + .25))
        srt.append(f"{i + 1}\n{stamp(cues[i])} --> {stamp(end)}\n{text}\n")
    clip.output(lang, "srt").write_text("\n".join(srt), encoding="utf-8")
    print(f"{lang}: {len(shown)} phrases, {sum(1 for *_, t in evs if '1c&H' in t)} spoken words")
    return out / "captions.ass"
