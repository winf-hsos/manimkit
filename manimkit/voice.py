"""Record a take with ElevenLabs: the whole script of one language in one call,
with the time of every character, so the cuts and the subtitles follow the
real voice.

Only the spoken text goes to the service, nothing else from the project. The
key comes from the environment variable ELEVENLABS_API_KEY and is never written
or printed. A take costs credits and carries a person's voice: it is not
overwritten unless asked (--force), and it stays in the private clip folder.
"""
from __future__ import annotations

import base64
import json
import os
import urllib.error
import urllib.request

from .project import Clip

API = "https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format={format}"


def record(clip: Clip, lang: str, force: bool = False):
    mp3, timing, settings = (clip.take(lang, s) for s in ("mp3", "json", "settings.json"))
    if mp3.exists() and not force:
        raise SystemExit(f"{mp3.name} exists; a new take replaces it only with --force")
    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise SystemExit("ELEVENLABS_API_KEY is not set; ask the owner of the voice to set it")
    v = clip.table("voice", lang)
    if "voice_id" not in v:
        raise SystemExit("clip.toml: [voice] needs voice_id")
    body = {"text": clip.spoken(lang), "model_id": v.get("model_id", "eleven_multilingual_v2"), "language_code": lang}
    if isinstance(v.get("settings"), dict):
        body["voice_settings"] = v["settings"]
    fmt = v.get("output_format", "mp3_44100_128")
    request = urllib.request.Request(API.format(voice=v["voice_id"], format=fmt), data=json.dumps(body).encode(),
                                     headers={"xi-api-key": key, "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=600) as response:
            answer = json.loads(response.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"ElevenLabs refused the take: HTTP {e.code} {e.read()[:300]!r}")
    mp3.write_bytes(base64.b64decode(answer["audio_base64"]))
    timing.write_text(json.dumps(answer["alignment"], ensure_ascii=False), encoding="utf-8")
    settings.write_text(json.dumps({"voice": v.get("name", ""), "voice_id": v["voice_id"], "model_id": body["model_id"],
                                    "language_code": lang, "voice_settings": body.get("voice_settings", "account defaults"),
                                    "output_format": fmt, "text": f"script.{lang}.txt"}, ensure_ascii=False, indent=1),
                        encoding="utf-8")
    print(f"{lang}: take recorded, {len(body['text'])} characters")
