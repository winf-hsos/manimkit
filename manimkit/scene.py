"""The base of every clip scene: design from the style.toml, the header, and
motions tied to the words of whichever language is being rendered.

    from manimkit.scene import *

    class Clip(ClipScene):
        def construct(self):
            self.header()
            title = self.txt("what number do you see?", 0, 2, .37, bold=True)
            self.at(0)                 # when sentence 0 starts
            self.show(title)
            self.at(1, mark=0)         # at the first marked word of sentence 1
            ...
            self.end()

Every text in the picture is English in every language (Nicolas, 2026-12-14):
only the voice and the subtitles change, so the scene has no translations.
render sets MANIMKIT_CLIP and MANIMKIT_LANG; run directly, the scene renders the
reference language from the current folder.
"""
from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path

import manimpango
import numpy as np
from manim import *  # noqa: F401,F403  (the scene author's namespace)
from manim import BOLD, NORMAL, FadeIn, FadeOut, Line, Scene, SurroundingRectangle, Text, VGroup, config

from .project import Clip

# the bottom band where the burned-in subtitles run; keep it free
SUBTITLE_TOP = -3.0
# the frame is 14.22 x 8 units; text stays within this distance of the centre
SAFE_X = 7.1


def p(x, y):
    return np.array([x, y, 0.])


@lru_cache(None)
def _installed() -> frozenset:
    return frozenset(manimpango.list_fonts())


@lru_cache(None)
def usable_font(name: str, fallback: str) -> str:
    """The style's font if Pango knows it, else a fallback, said once."""
    if name in _installed():
        return name
    print(f"manimkit: font {name!r} is not installed, using {fallback!r}")
    return fallback


class ClipScene(Scene):
    """A scene timed to a narration (build/<lang>/cues.json, words.json, marks.json)."""

    def setup(self):
        self.clip = Clip(os.environ.get("MANIMKIT_CLIP", "."))
        self.lang = os.environ.get("MANIMKIT_LANG", self.clip.reference)
        self.style = self.clip.style
        build = self.clip.root / "build" / self.lang
        if not (build / "cues.json").is_file():
            raise SystemExit(f"no timing in {build}: run python -m manimkit render (or --draft) first")
        self.cues = json.loads((build / "cues.json").read_text())
        self.words = json.loads((build / "words.json").read_text(encoding="utf-8"))
        self.marks = json.loads((build / "marks.json").read_text())
        self.text_font = usable_font(self.style.text_font, "Arial")
        self.code_font = usable_font(self.style.code_font, "Consolas")
        self.camera.background_color = self.style.background
        self.brand = VGroup()
        self.late = []

    # --- time ---------------------------------------------------------------
    def time_of(self, i: int, offset: float = 0, mark: int | None = None) -> float:
        """Seconds into the video: sentence i starts, or its mark-th marked word, plus offset."""
        if not 0 <= i < len(self.words):
            raise IndexError(f"sentence {i}: the script has {len(self.words)}")
        if mark is None:
            return self.cues[i] + offset
        marks = self.marks[i]
        if mark >= len(marks):
            raise IndexError(f"sentence {i} has {len(marks)} marks, not {mark + 1}")
        return self.cues[i] + self.words[i][marks[mark]][1] + offset

    def at(self, i: int, offset: float = 0, mark: int | None = None):
        """Wait until sentence i (or one of its marked words) is spoken.

        A plain offset is fine for a moment shortly after a sentence starts;
        to follow a word, mark it in every script and use mark=, so each
        language keeps the motion on its own word.
        """
        dt = self.time_of(i, offset, mark) - self.time
        if dt >= 1 / config.frame_rate:
            self.wait(dt, frozen_frame=True)
        if dt < -.38:
            self.late.append((i, mark, round(-dt, 2)))
            print(f"manimkit: late by {-dt:.2f} s at sentence {i}" + (f", mark {mark}" if mark is not None else ""))

    def end(self):
        """Hold the last picture until the narration ends."""
        rest = self.cues[-1] - self.time
        if rest >= 1 / config.frame_rate:
            self.wait(rest, frozen_frame=True)

    # --- text and shapes ----------------------------------------------------
    @lru_cache(None)
    def _glyph(self, s: str, mono: bool, bold: bool) -> Text:
        return Text(s, font=self.code_font if mono else self.text_font, font_size=60,
                    weight=BOLD if bold else NORMAL, disable_ligatures=True)

    def txt(self, s, x, y, h=.32, color=None, mono=False, bold=False, align=0):
        """Text whose digit height is h units, centred on (x, y); align=1 starts at x, -1 ends at x."""
        m = self._glyph(str(s), mono, bold).copy()
        m.scale(h / self._glyph("0", mono, bold).height).set_color(color or self.style.white)
        m.move_to(p(x + align * m.width / 2, y))
        if m.get_left()[0] < -SAFE_X or m.get_right()[0] > SAFE_X:
            raise ValueError(f"text runs out of the picture: {s!r}")
        return m

    def num(self, s, x, y, h=.72, color=None):
        """A number in the code font, bold."""
        return self.txt(s, x, y, h, color, mono=True, bold=True)

    def line(self, x0, x1, y, color=None, width=2):
        return Line(p(x0, y), p(x1, y), color=color or self.style.gray_dark, stroke_width=width)

    def rim(self, group, pad=.19):
        """A rounded frame in the lead color around what belongs together."""
        return SurroundingRectangle(group, buff=pad, corner_radius=.15, stroke_width=3, color=self.style.blue)

    def heading(self, title: str, part: str = ""):
        """One line at the top left, with an optional label at the right; never two lines."""
        if "\n" in title or "\n" in part:
            raise ValueError("a scene heading has one line")
        group = VGroup(self.txt(title, -6.26, 2.52, .34, self.style.white, bold=True, align=1))
        if part:
            group.add(self.txt(part, 6.26, 2.53, .28, self.style.blue, mono=True, bold=True, align=-1))
        return group

    def header(self):
        """The site at the top left, the topic at the right, a thin rule below; stays all through."""
        items = [self.line(-6.26, 6.26, 3.02, self.style.gray_dark, 1.4)]
        if self.clip.brand:
            items.append(self.txt(self.clip.brand, -6.26, 3.37, .19, self.style.gray_light, bold=True, align=1))
        if self.clip.topic:
            items.append(self.txt(self.clip.topic, 6.26, 3.37, .19, self.style.gray_light, align=-1))
        self.brand = VGroup(*items)
        self.add(self.brand)
        return self.brand

    # --- motion ---------------------------------------------------------------
    def show(self, *objects, t=.35):
        self.play(*(FadeIn(m, shift=.08 * np.array([0, 1, 0])) for m in objects), run_time=t)

    def wipe(self, i: int | None = None, lead: float = .5):
        """Clear everything but the header, ending `lead` seconds before sentence i."""
        if i is not None:
            self.at(i, -lead)
        rest = [m for m in self.mobjects if m is not self.brand]
        if rest:
            self.play(*(FadeOut(m) for m in rest), run_time=.32)
            self.remove(*rest)
