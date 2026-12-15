"""Tests that run without Manim, a voice take or the network."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from manimkit import captions, narration  # noqa: E402
from manimkit.project import Clip, parse_line  # noqa: E402
from manimkit.style import load_style  # noqa: E402


class Style(unittest.TestCase):
    def test_roles_named_colors_and_stagekit_defaults(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "style.toml"
            f.write_text('[colors]\nblue = "ff2d8a"\n[colors.led]\nred = "E03131"\n[colors.light]\nblue = "94004A"\n'
                         '[fonts]\ncode = "Consolas"\n', encoding="utf-8")
            s = load_style(f)
        self.assertEqual(s.blue, "#FF2D8A")             # own value, never the light one
        self.assertEqual(s.yellow, "#FFD23F")           # stagekit's default
        self.assertEqual(s.color("led-red"), "#E03131")
        self.assertEqual((s.text_font, s.code_font), ("Arial", "Consolas"))

    def test_preset_from_stagekit(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "style.toml"
            f.write_text('[stagekit]\npreset = "hsos"\n', encoding="utf-8")
            s = load_style(f)
        self.assertEqual(s.text_font, "Roboto")


class Script(unittest.TestCase):
    def test_marks_are_neither_spoken_nor_shown(self):
        s = parse_line("So |one four, |no two make |five.")
        self.assertEqual(s.text, "So one four, no two make five.")
        self.assertEqual(s.marks, [1, 3, 6])
        self.assertEqual(s.said, s.text)

    def test_a_word_can_be_shown_one_way_and_spoken_another(self):
        s = parse_line("That is the |AND{and} gate, not XOR{ex-or}.")
        self.assertEqual(s.text, "That is the AND gate, not XOR.")
        self.assertEqual(s.said, "That is the and gate, not ex-or.")
        self.assertEqual(s.marks, [3])
        with self.assertRaises(ValueError):
            parse_line("a {and} alone")

    def test_languages_need_the_same_marks(self):
        with tempfile.TemporaryDirectory() as d:
            clip = make_clip(Path(d))
            (clip.root / "script.de.txt").write_text("Welche Zahl?\nJede Stelle ist doppelt so viel wert.\n", encoding="utf-8")
            with self.assertRaises(SystemExit):
                clip.script("de")


class Timeline(unittest.TestCase):
    def test_reference_follows_its_pauses(self):
        self.assertEqual(narration.timeline([2.0, 3.0], start=.5, pause=.6, pauses={"1": 4.0}), [.5, 3.1, 10.1])

    def test_translation_keeps_pauses_and_never_hurries(self):
        ref = [.5, 3.1, 10.1]
        cues = narration.timeline([2.5, 1.0], ref_cues=ref, ref_ends=[2.0, 3.0])
        self.assertEqual(cues, [.5, 3.6, 10.6])   # longer first sentence pushes, the short second keeps its slot


class Captions(unittest.TestCase):
    words = [[["one", 0, .3], ["two,", .35, .7], ["three", .8, 1.1], ["four", 1.15, 1.5]]]

    def test_a_wide_sentence_splits_after_the_comma(self):
        shown = captions.phrases([0, 2], self.words, lambda items: 100 * len(items), width=250)
        self.assertEqual([[w for w, *_ in p] for p in shown], [["one", "two,"], ["three", "four"]])

    def test_one_word_lights_up_at_a_time_without_overlap(self):
        _, evs = captions.events([0, 2], self.words, lambda items: 0, "&H3FD2FF")
        self.assertTrue(all(a[1] <= b[0] for a, b in zip(evs, evs[1:])))
        self.assertTrue(all(e[2].count(r"\1c") <= 1 for e in evs))
        self.assertEqual(captions.ass_color("#FFD23F"), "&H003FD2FF")


class Draft(unittest.TestCase):
    def test_estimated_timing_writes_cues_words_and_marks(self):
        with tempfile.TemporaryDirectory() as d:
            clip = make_clip(Path(d))
            cues, words = narration.estimate(clip, "en")
            build = clip.root / "build" / "en"
            self.assertEqual(len(cues), 3)
            self.assertEqual(json.loads((build / "marks.json").read_text()), [[], [4]])
            self.assertTrue((build / "draft").exists())
            captions.write(clip, "en")
            self.assertTrue((build / "captions.ass").exists())


def make_clip(folder: Path) -> Clip:
    style = folder / "style.toml"
    style.write_text("[colors]\n", encoding="utf-8")
    (folder / "clip.toml").write_text('[clip]\nid = "t"\nstyle = "style.toml"\n', encoding="utf-8")
    (folder / "script.en.txt").write_text("Which number?\nEvery place is worth |twice as much.\n", encoding="utf-8")
    return Clip(folder)


if __name__ == "__main__":
    unittest.main()
