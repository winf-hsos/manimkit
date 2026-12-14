"""manimkit on the command line.

    python -m manimkit new <folder> --style <style.toml>
    python -m manimkit render <folder> [--lang en] [--draft] [--quality l|m|h]
    python -m manimkit voice <folder> --lang de [--force]
    python -m manimkit publish <folder> --to <media folder> [--lang en de]
    python -m manimkit style <style.toml>
"""
import argparse
import sys
from pathlib import Path

from . import render, voice
from .project import Clip
from .style import load_style


def main(argv=None):
    ap = argparse.ArgumentParser(prog="manimkit")
    sub = ap.add_subparsers(dest="command", required=True)
    n = sub.add_parser("new", help="start a clip folder from the template")
    n.add_argument("folder", type=Path)
    n.add_argument("--style", type=Path, required=True, help="the stagekit style.toml the clip takes its design from")
    n.add_argument("--id")
    r = sub.add_parser("render", help="render one language (or all with --lang all)")
    r.add_argument("folder", type=Path)
    r.add_argument("--lang", default=None, help="a language, or all; default the reference")
    r.add_argument("--draft", action="store_true", help="silent, with timing estimated from the text")
    r.add_argument("--quality", choices="lmhk", default="h")
    v = sub.add_parser("voice", help="record the take of one language with ElevenLabs")
    v.add_argument("folder", type=Path)
    v.add_argument("--lang", required=True)
    v.add_argument("--force", action="store_true", help="replace an existing take")
    p = sub.add_parser("publish", help="copy finished films and stills into a media folder")
    p.add_argument("folder", type=Path)
    p.add_argument("--to", type=Path, required=True)
    p.add_argument("--lang", nargs="*")
    s = sub.add_parser("style", help="show the colors and fonts a style.toml gives a clip")
    s.add_argument("file", type=Path)
    a = ap.parse_args(argv)

    if a.command == "new":
        render.new(a.folder, a.style, a.id)
    elif a.command == "style":
        st = load_style(a.file)
        for k, val in {**st.colors, **st.named}.items():
            print(f"{k:12} {val}")
        print(f"{'text font':12} {st.text_font}\n{'code font':12} {st.code_font}")
    else:
        clip = Clip(a.folder)
        if a.command == "voice":
            voice.record(clip, a.lang, a.force)
        elif a.command == "render":
            langs = clip.languages() if a.lang == "all" else [a.lang or clip.reference]
            langs.sort(key=lambda l: l != clip.reference)   # the reference sets the pace, so it goes first
            for lang in langs:
                render.render(clip, lang, a.quality, a.draft)
        elif a.command == "publish":
            render.publish(clip, a.to, a.lang or clip.languages())


if __name__ == "__main__":
    sys.exit(main())
