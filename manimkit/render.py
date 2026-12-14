"""From a clip folder to a finished film per language.

    render   timing (from the take, or estimated for a draft), subtitles, music,
             the scene with Manim, the still, then picture, voice, music and
             subtitles mixed into build/<lang>/<id>.<lang>.mp4
    publish  copy the finished films and stills where a platform wants them
    new      start a clip folder from the template
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

from . import captions, music, narration
from .project import Clip

TEMPLATE = Path(__file__).resolve().parent.parent / "template"
QUALITY = {"l": "-ql", "m": "-qm", "h": "-qh", "k": "-qk"}


def run(cmd, cwd=None, env=None):
    result = subprocess.run(cmd, cwd=cwd, env=env)
    if result.returncode:
        raise SystemExit(f"failed: {cmd[0]} {' '.join(map(str, cmd[1:4]))} …")


def scene(clip: Clip, lang: str, quality: str, python: str) -> Path:
    """Render the scene for one language; returns the silent movie."""
    out = clip.build(lang)
    env = {**os.environ, "MANIMKIT_CLIP": str(clip.root), "MANIMKIT_LANG": lang, "PYTHONPATH": os.pathsep.join(
        filter(None, [str(Path(__file__).resolve().parent.parent), os.environ.get("PYTHONPATH")]))}
    run([python, "-m", "manim", QUALITY[quality], "--fps", "30", "-v", "WARNING", "--progress_bar", "none",
         "--media_dir", str(out / "media"), str(clip.root / clip.scene_file), clip.scene_class], cwd=clip.root, env=env)
    movies = sorted((out / "media" / "videos").glob(f"**/{clip.scene_class}.mp4"), key=lambda f: f.stat().st_mtime)
    if not movies:
        raise SystemExit("Manim wrote no movie")
    return movies[-1]


def mix(clip: Clip, lang: str, movie: Path, draft: bool) -> Path:
    out = clip.build(lang)
    target = clip.output(lang)
    m = clip.table("music", lang)
    a = clip.table("audio", lang)
    piano = bool(m.get("piano", False)) and not draft
    inputs = ["-i", str(movie)]
    if draft:
        audio = ["-an"]
    else:
        inputs += ["-i", "voice.wav"]
        master = f"volume={a.get('voice_gain_db', 6.5)}dB,alimiter=limit=0.82:attack=5:release=100:level=0:latency=1"
        if piano:
            inputs += ["-i", "piano.wav"]
            graph = (f"[1:a]{master},pan=stereo|c0=c0|c1=c0[v];[2:a]volume={m.get('level', -12.5)}dB[p];"
                     "[v][p]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.83:level=0:latency=1[m]")
        else:
            graph = f"[1:a]{master},pan=stereo|c0=c0|c1=c0[m]"
        audio = ["-filter_complex", graph, "-map", "0:v", "-map", "[m]", "-c:a", "aac", "-b:a", "224k", "-ar", "48000",
                 "-metadata:s:a:0", f"language={a.get('language_tag', lang)}"]
    run(["ffmpeg", "-loglevel", "error", "-y", *inputs, *audio, "-vf", "ass=captions.ass", "-c:v", "libx264", "-preset", "veryfast",
         "-crf", str(a.get("crf", 16)), "-pix_fmt", "yuv420p", "-metadata", f"title={clip.title}" + (f" | {clip.brand}" if clip.brand else ""),
         "-movflags", "+faststart", target.name], cwd=out)
    return target


def still(clip: Clip, lang: str, movie: Path) -> Path:
    """The poster frame, from the picture without subtitles."""
    target = clip.output(lang, "jpg")
    run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(clip.still), "-i", str(movie), "-frames:v", "1", "-q:v", "2", str(target)])
    return target


def render(clip: Clip, lang: str, quality: str = "h", draft: bool = False, python: str = sys.executable):
    if draft or not clip.take(lang, "json").is_file():
        if not draft:
            print(f"{lang}: no take yet, rendering a silent draft with estimated timing")
        draft = True
        cues, words = narration.estimate(clip, lang)
    else:
        cues, words = narration.narrate(clip, lang)
    narration.report(clip, lang, cues, words)
    captions.write(clip, lang)
    if not draft and clip.table("music", lang).get("piano", False):
        music.write(clip.build(lang) / "piano.wav", cues[-1])
    movie = scene(clip, lang, "l" if draft and quality == "h" else quality, python)
    poster = still(clip, lang, movie)
    film = mix(clip, lang, movie, draft)
    size = film.stat().st_size / 2 ** 20
    limit = float(clip.table("output").get("max_mb", 10))
    print(f"{lang}: {film} ({size:.1f} MB{', draft' if draft else ''}), still {poster.name}")
    if size > limit:
        print(f"{lang}: larger than {limit:g} MB, too large for the platform; shorten the clip or raise crf in [audio]")
    return film


def publish(clip: Clip, to: Path, langs: list[str]):
    """Copy <id>.<lang>.mp4 and .jpg of finished (not draft) renders into `to`."""
    to.mkdir(parents=True, exist_ok=True)
    for lang in langs:
        if (clip.build(lang) / "draft").exists():
            raise SystemExit(f"{lang}: the last render is a draft without voice; render it with its take first")
        for suffix in ("mp4", "jpg"):
            source = clip.output(lang, suffix)
            if not source.is_file():
                raise SystemExit(f"{source} does not exist; render {lang} first")
            shutil.copy2(source, to / source.name)
            print(f"copied {source.name} to {to}")


def new(folder: Path, style: Path, clip_id: str | None = None):
    if folder.exists() and any(folder.iterdir()):
        raise SystemExit(f"{folder} is not empty")
    shutil.copytree(TEMPLATE, folder, dirs_exist_ok=True)
    clip_id = clip_id or folder.name
    rel = os.path.relpath(Path(style).resolve(), folder.resolve()).replace("\\", "/")
    if rel.startswith("../../../"):          # far away, such as a repository beside OneDrive
        rel = Path(style).resolve().as_posix()
    toml = folder / "clip.toml"
    toml.write_text(toml.read_text(encoding="utf-8").replace("{id}", clip_id).replace("{style}", rel), encoding="utf-8")
    print(f"new clip {clip_id} in {folder}; style from {rel}")
