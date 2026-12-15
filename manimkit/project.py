"""A clip project: one folder with clip.toml, the scene, a script per language
and the voice takes. Everything in it is private production material; only the
finished MP4 and its still leave it (publish).

    clip.toml          settings, see template/clip.toml
    scene.py           the animation, a ClipScene (manimkit.scene)
    script.en.txt      one spoken sentence per line, in the reference language
    script.de.txt      the same sentences in another language, line by line
    take.<lang>.mp3    the recorded voice (voice.py), with
    take.<lang>.json   its character times and
    take.<lang>.settings.json   voice, model and settings it was made with
    build/<lang>/      everything rendered from these, safe to delete

A `|` in front of a word in a script is a mark: the scene can tie a motion to
it (self.at(i, mark=k)), and the translation puts its marks on the matching
words, so every language keeps the picture in step with its own words. Marks
are never spoken and never shown.

A word can say how it is spoken: `AND{and}` shows AND in the subtitles and
has the voice say "and", where it would spell out the letters otherwise.
Punctuation goes after the braces (`AND{and},`); the spoken form is one word.
"""
from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .style import Style, load_style

MARK = "|"
SAID = re.compile(r"^(.+?)\{([^{}\s]+)\}([^{}]*)$")


@dataclass
class Sentence:
    text: str                 # as shown, without marks
    marks: list[int]          # indices of the marked words
    said: str = ""            # as spoken, where a word says so with {…}; else the text

    def __post_init__(self):
        self.said = self.said or self.text


def parse_line(line: str) -> Sentence:
    words, said, marks = [], [], []
    for k, word in enumerate(line.split()):
        if word.startswith(MARK):
            marks.append(k)
            word = word[len(MARK):]
        if not word:
            raise ValueError(f"a mark stands alone in: {line}")
        m = SAID.match(word)
        if m:
            words.append(m[1] + m[3])
            said.append(m[2] + m[3])
        elif "{" in word or "}" in word:
            raise ValueError(f"a spoken form needs a word in front and no space inside: {word}")
        else:
            words.append(word)
            said.append(word)
    return Sentence(" ".join(words), marks, " ".join(said))


def parse_script(text: str) -> list[Sentence]:
    """The sentences of a script: one per line, blank lines and # comments ignored."""
    return [parse_line(line.strip()) for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]


class Clip:
    def __init__(self, root: str | Path):
        self.root = Path(root).resolve()
        file = self.root / "clip.toml"
        if not file.is_file():
            raise SystemExit(f"{file} does not exist; start a clip with: python -m manimkit new <folder>")
        self.config = tomllib.loads(file.read_text(encoding="utf-8"))
        c = self.config.get("clip", {})
        for key in ("id", "style"):
            if key not in c:
                raise SystemExit(f"clip.toml: [clip] needs {key}")
        self.id: str = c["id"]
        self.title: str = c.get("title", self.id)
        self.topic: str = c.get("topic", "")
        self.brand: str = c.get("brand", "")
        self.reference: str = c.get("reference", "en")
        self.speed: float = float(c.get("speed", 1.0))
        self.still: float = float(c.get("still", 1.0))
        self.scene_file: str = c.get("scene", "scene.py")
        self.scene_class: str = c.get("class", "Clip")
        self.style_path = (self.root / c["style"]).resolve()

    # --- settings by table, with a table per language on top ---------------
    def table(self, name: str, lang: str | None = None) -> dict:
        base = {k: v for k, v in self.config.get(name, {}).items() if not isinstance(v, dict) or k not in self.languages()}
        if lang and isinstance(self.config.get(name, {}).get(lang), dict):
            base.update(self.config[name][lang])
        return base

    def languages(self) -> list[str]:
        return sorted(p.name.split(".")[1] for p in self.root.glob("script.*.txt"))

    @property
    def style(self) -> Style:
        return load_style(self.style_path)

    def script(self, lang: str) -> list[Sentence]:
        file = self.root / f"script.{lang}.txt"
        if not file.is_file():
            raise SystemExit(f"{file} does not exist")
        sentences = parse_script(file.read_text(encoding="utf-8"))
        if lang != self.reference and (self.root / f"script.{self.reference}.txt").is_file():
            ref = self.script(self.reference)
            if len(ref) != len(sentences):
                raise SystemExit(f"script.{lang}.txt has {len(sentences)} sentences, script.{self.reference}.txt {len(ref)}")
            for i, (a, b) in enumerate(zip(ref, sentences)):
                if len(a.marks) != len(b.marks):
                    raise SystemExit(f"sentence {i}: {len(a.marks)} marks in {self.reference}, {len(b.marks)} in {lang}")
        return sentences

    def spoken(self, lang: str) -> str:
        """The text the voice reads: the sentences, one per line, without marks."""
        return "\n".join(s.said for s in self.script(lang))

    def take(self, lang: str, suffix: str) -> Path:
        return self.root / f"take.{lang}.{suffix}"

    def build(self, lang: str) -> Path:
        folder = self.root / "build" / lang
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def output(self, lang: str, suffix: str = "mp4") -> Path:
        return self.build(lang) / f"{self.id}.{lang}.{suffix}"


def words_of(sentence: str) -> list[str]:
    return re.findall(r"\S+", sentence)
