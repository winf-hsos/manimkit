"""The voice of a clip, laid on its timeline.

From one take per language (take.<lang>.mp3 with its character times) this cuts
the sentences at the quietest point between them, reduces the noise, slows
them to the clip's pace without changing the pitch, matches the level and
places each sentence on the timeline. It writes into build/<lang>/:

    voice.wav     the narration, mono
    cues.json     when each sentence starts, in seconds of the video, and the end
    words.json    per sentence [word, start, end], from the sentence start
    marks.json    per sentence the indices of its marked words

The reference language sets the pace: a sentence follows the one before after
its pause ([timing] pause, and pauses for single sentences, such as the time to
think after a question). Another language keeps the pause after each sentence
and never gets a shorter slot than the reference, so the picture, which was
made for the reference, never has to hurry.

Without a take, `estimate` times the words from their length, so a scene can be
previewed silently before anyone records (step 1 of the workflow).
"""
from __future__ import annotations

import json
import re
import subprocess

import numpy as np
from scipy import ndimage, signal
from scipy.io import wavfile

from .project import Clip

RATE = 44100


def ff(*args, raw=None):
    return subprocess.check_output(["ffmpeg", "-v", "error", "-y", *args], input=raw)


def read(path) -> np.ndarray:
    return np.frombuffer(ff("-i", str(path), "-ar", str(RATE), "-ac", "1", "-f", "f32le", "-"), "<f4").copy()


def db(power):
    return 10 * np.log10(1e-14 + power)


def clean(voice: np.ndarray) -> np.ndarray:
    """Spectral noise reduction, gentle enough to keep breaths and soft consonants."""
    voice = signal.sosfiltfilt(signal.butter(3, 68, btype="highpass", fs=RATE, output="sos"), voice).astype("float32")
    n = 1536
    kw = dict(fs=RATE, nperseg=n, noverlap=3 * n // 4)
    _, _, z = signal.stft(voice, **kw)
    power = abs(z) ** 2
    rms = db(power.sum(axis=0) * 4 / 3)
    quiet = (rms < -51) & (rms > -63)
    if quiet.sum() < 3:
        quiet = rms < np.quantile(rms, .035)
    noise = ndimage.gaussian_filter1d(np.mean(power[:, quiet], axis=1), 1.25)
    snr = ndimage.gaussian_filter(power, (1.0, 1.3)) / (noise[:, None] + 1e-14)
    gain = .095 + .905 * snr ** 1.45 / (snr ** 1.45 + 12 ** 1.45)
    gain = ndimage.gaussian_filter(gain, (1.4, .95))
    envelope = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(rms, size=5), 2)
    gain *= .21 + .79 / (1 + np.exp(-(envelope + 44) / 3))
    return signal.istft(z * gain, **kw)[1][:len(voice)].astype("float32")


def slow(x: np.ndarray, speed: float) -> np.ndarray:
    if speed == 1:
        return x
    return np.frombuffer(ff("-ar", str(RATE), "-ac", "1", "-f", "f32le", "-i", "-", "-af", f"atempo={speed}", "-f", "f32le", "-",
                            raw=np.asarray(x, "<f4").tobytes()), "<f4").copy()


def active_rms(w: np.ndarray) -> float:
    """The level of speech, without the silence between words."""
    levels = np.mean(w[:len(w) // 882 * 882].reshape(-1, 882) ** 2, axis=1)
    return float(np.sqrt(np.mean(levels[levels > np.max(levels) * .002])))


def timeline(ends, start=0.5, pause=0.6, pauses=None, ref_cues=None, ref_ends=None):
    """When each sentence starts, plus the end of the last one.

    ends[i] is how long sentence i speaks, from its first word to the end of
    its last. Alone, each sentence follows the one before after its pause.
    With a reference (its cues and ends), each keeps the reference's pause and
    never gets a shorter slot than there.
    """
    pauses = {int(k): float(v) for k, v in (pauses or {}).items()}
    if ref_cues is None:
        cues = [round(start, 4)]
        for i, end in enumerate(ends):
            cues.append(round(cues[-1] + end + pauses.get(i, pause), 4))
        return cues
    if len(ref_cues) != len(ends) + 1:
        raise SystemExit(f"the reference has {len(ref_cues) - 1} sentences, this language {len(ends)}")
    cues = [ref_cues[0]]
    for i, end in enumerate(ends):
        ref_pause = ref_cues[i + 1] - (ref_cues[i] + ref_ends[i])
        slot = max(end + ref_pause, ref_cues[i + 1] - ref_cues[i])
        cues.append(round(cues[-1] + slot, 4))
    return cues


def reference_timing(clip: Clip, lang: str):
    """(cues, ends) of the reference language, or (None, None) for the reference itself."""
    if lang == clip.reference:
        return None, None
    folder = clip.root / "build" / clip.reference
    try:
        cues = json.loads((folder / "cues.json").read_text())
        words = json.loads((folder / "words.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"render the reference language first: python -m manimkit render {clip.root} --lang {clip.reference}")
    return cues, [w[-1][2] for w in words]


def write(clip: Clip, lang: str, cues, words, voice=None, draft=False):
    out = clip.build(lang)
    if voice is not None:
        wavfile.write(out / "voice.wav", RATE, voice)
    elif (out / "voice.wav").exists():
        (out / "voice.wav").unlink()
    (out / "cues.json").write_text(json.dumps(cues))
    (out / "words.json").write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
    (out / "marks.json").write_text(json.dumps([s.marks for s in clip.script(lang)]))
    if draft:
        (out / "draft").write_text("timing estimated from the text, no voice\n")
    else:
        (out / "draft").unlink(missing_ok=True)


def estimate(clip: Clip, lang: str, chars_per_second: float = 13.0):
    """Timing from the length of the words alone, for a silent preview."""
    rate = chars_per_second * clip.speed
    words = []
    for sentence in clip.script(lang):
        t, timed = 0.0, []
        for w in sentence.text.split():
            d = (len(w) + 1) / rate
            timed.append([w, round(t, 4), round(t + d - .04, 4)])
            t += d + (.25 if w[-1] in ",;:" else 0)
        words.append(timed)
    t = clip.table("timing", lang)
    ref_cues, ref_ends = reference_timing(clip, lang)
    cues = timeline([w[-1][2] for w in words], t.get("start", .5), t.get("pause", .6), t.get("pauses"), ref_cues, ref_ends)
    write(clip, lang, cues, words, draft=True)
    return cues, words


def narrate(clip: Clip, lang: str):
    """voice.wav, cues, words and marks from the recorded take."""
    take = clip.take(lang, "json")
    if not take.is_file():
        raise SystemExit(f"{take.name} does not exist: record it (python -m manimkit voice) or render a silent draft (--draft)")
    A = json.loads(take.read_text(encoding="utf-8"))
    chars = "".join(A["characters"])
    if chars.strip() != clip.spoken(lang).strip():
        raise SystemExit(f"take.{lang} was recorded from another text than script.{lang}.txt; record it again or restore the script")
    a, b = (np.array(A[f"character_{k}_times_seconds"]) for k in ("start", "end"))
    lines = list(re.finditer(r"[^\n]+", chars))
    voice = clean(read(clip.take(lang, "mp3")))
    speed = clip.speed
    t = clip.table("timing", lang)
    comma_pauses = {int(k): float(v) for k, v in t.get("comma_pauses", {}).items()}

    def level(k):
        return np.mean(voice[max(0, k - 520):k + 520].astype(float) ** 2)

    # cut at the quietest point between two sentences
    cuts = [max(0, round((a[lines[0].start()] - .12) * RATE))]
    for prev, nxt in zip(lines, lines[1:]):
        end, start = b[prev.end() - 1], a[nxt.start()]
        lo, hi = int((end + .02) * RATE), int((start - .02) * RATE)
        if hi <= lo:
            lo, hi = int(((end + start) / 2 - .06) * RATE), int(((end + start) / 2 + .06) * RATE)
        cuts.append(min(range(lo, hi + 1, 40), key=level))
    cuts.append(min(len(voice), round((b[-1] + .35) * RATE)))

    sentences = clip.script(lang)
    pieces, words = [], []
    for i, m in enumerate(lines):
        piece = voice[cuts[i]:cuts[i + 1]].copy()
        found = [[w.group(), a[m.start() + w.start()], b[m.start() + w.end() - 1]] for w in re.finditer(r"\S+", m.group())]
        for k, shown in enumerate(sentences[i].text.split()):
            found[k][0] = shown          # the subtitles show AND where the voice said "and"
        if i in comma_pauses:
            # silence after each comma, in seconds of the video: time for the
            # picture to show one thing after the other
            gap = np.zeros(round(comma_pauses[i] * speed * RATE), np.float32)
            parts, last, shift = [], 0, 0.
            for k, (w, s, e) in enumerate(found):
                found[k][1] += shift
                found[k][2] += shift
                if w.endswith(",") and k + 1 < len(found):
                    lo = int((e + .01) * RATE) - cuts[i]
                    hi = int((found[k + 1][1] - shift - .01) * RATE) - cuts[i]
                    cut = min(range(lo, max(lo, hi) + 1, 20), key=lambda j: level(j + cuts[i]))
                    parts += [piece[last:cut], gap]
                    last, shift = cut, shift + len(gap) / RATE
            piece = np.concatenate(parts + [piece[last:]])
        for side in (piece, piece[::-1]):
            nfade = 900
            side[:nfade] *= np.sin(np.linspace(0, np.pi / 2, nfade)) ** 2
        piece = slow(piece, speed)
        first = a[m.start()]
        pieces.append((piece, (first - cuts[i] / RATE) / speed))   # with the silence before the first word
        words.append([[w, round((s - first) / speed - .013, 4), round((e - first) / speed - .013, 4)] for w, s, e in found])

    ref_cues, ref_ends = reference_timing(clip, lang)
    cues = timeline([w[-1][2] for w in words], t.get("start", .5), t.get("pause", .6), t.get("pauses"), ref_cues, ref_ends)

    audio = clip.table("audio", lang)
    target = 10 ** (float(audio.get("voice_rms", -23.6)) / 20)
    joined = np.concatenate([p for p, _ in pieces])
    gain = min(target / active_rms(joined), .95 / max(abs(joined)))
    x = np.zeros(round(cues[-1] * RATE) + RATE, np.float32)
    for (piece, lead), cue in zip(pieces, cues):
        start = max(0, round((cue - lead) * RATE))
        x[start:start + len(piece)] += piece[:len(x) - start] * gain
    # a very quiet, even room tone, so the cuts never fall into digital silence
    bed = signal.lfilter([1], [1, -.93], np.random.default_rng(42).standard_normal(len(x)))
    x += (bed * 10 ** (-77 / 20) / np.sqrt(np.mean(bed ** 2))).astype("float32")
    write(clip, lang, cues, words, x[:round(cues[-1] * RATE)])
    return cues, words


def report(clip: Clip, lang: str, cues, words):
    ref_cues, _ = reference_timing(clip, lang)
    print(f"{lang}: {len(words)} sentences, {round(cues[-1], 2)} s", f"(reference {round(ref_cues[-1], 2)} s)" if ref_cues else "")
    if ref_cues:
        for i in range(len(words)):
            longer = (cues[i + 1] - cues[i]) - (ref_cues[i + 1] - ref_cues[i])
            if longer > .4:
                print(f"  sentence {i}: {longer:+.2f} s longer than in {clip.reference}")
