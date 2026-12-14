# manimkit

Short explanatory videos with [Manim Community](https://www.manim.community/) 0.22.1, designed like the
[stagekit](https://github.com/winf-hsos/stagekit) slides they belong with: colors and fonts come from the
deck's `style.toml`, read with stagekit's own rules. A narration recorded with ElevenLabs is cut, slowed and
levelled; subtitles with the spoken word highlighted are burned into the picture; further languages change
only the voice and the subtitles, while every text in the picture stays English.

```
python -m manimkit new <folder> --style <style.toml>      # a clip from the template
python -m manimkit render <folder> --draft                # silent preview, timing estimated from the text
python -m manimkit voice <folder> --lang en               # record the take (ELEVENLABS_API_KEY)
python -m manimkit render <folder> --lang all             # the finished film per language
python -m manimkit publish <folder> --to <media folder>   # copy films and stills
```

A `|` before a word in a script is a mark; `self.at(i, mark=k)` in the scene waits for that word in whatever
language is rendered, so a translation keeps the picture in step by placing its marks, without touching the
scene.

`SKILL.md` is the workflow for agents (German), `docs/guidelines.md` what makes a good clip, `docs/hocs.md`
how a clip reaches hands-on-computer-science.de. Clip folders with scripts, takes and timings are private
production material and stay out of this repository.

Requirements: Python 3.14, `pip install -r requirements.txt`, FFmpeg with libass, stagekit (found via
`$STAGEKIT`, `~/.claude/skills/stagekit` or `C:\code\stagekit`). Tests: `python -m unittest discover -s tests`.
