"""A quiet piano miniature under the voice: an original 24-bar piece in D major
at 60 beats per minute, synthesized here, so no recording rights are involved.
It repeats from the start when a clip is longer than its 96 seconds and ends
with a held chord and a fade.
"""
from __future__ import annotations

from functools import lru_cache
from math import ceil

import numpy as np
from scipy import signal
from scipy.io import wavfile

RATE = 44100

# bass, inner note, then (beat offset, pitch) in the upper voice; MIDI pitches
BARS = [
 (38,57,[(.13,66),(2,64),(3,62)]),
 (45,52,[(.25,61),(2.15,57)]),
 (47,54,[(.12,62),(1.6,64),(2.61,66)]),
 (43,50,[(.32,62),(2.5,59)]),
 (42,57,[(.24,62),(2.12,69)]),
 (40,52,[(.15,67),(2.1,64),(3.1,62)]),
 (45,52,[(.11,62),(2.2,61)]),
 (38,54,[(.18,62)]),
 (43,50,[(.18,59),(1.58,62),(2.64,66)]),
 (42,54,[(.25,64),(2.15,62)]),
 (40,55,[(.24,59),(2.14,64)]),
 (45,52,[(.18,62),(2.17,61)]),
 (38,57,[(.21,66),(2,64),(3.07,62)]),
 (37,52,[(.23,61),(2.23,57)]),
 (35,54,[(.22,59),(1.7,62),(2.73,66)]),
 (43,50,[(.22,62),(2.43,59)]),
 (42,57,[(.15,62),(1.63,64),(2.72,66)]),
 (40,52,[(.21,67),(2.24,64)]),
 (45,52,[(.12,62),(2.3,61)]),
 (47,54,[(.23,62),(2.35,57)]),
 (43,50,[(.2,59),(1.85,62),(3.05,64)]),
 (38,54,[(.2,62)]),
 (45,52,[(.28,57),(2.3,61)]),
 (38,54,[(.25,57),(.42,62)])]


@lru_cache(None)
def key(m: int) -> np.ndarray:
    """One struck note: slightly detuned strings, stiff-string partials, a short hammer noise and two decay rates."""
    rng = np.random.default_rng(1000 + m)
    f = 440 * 2 ** ((m - 69) / 12)
    t = np.arange(round(RATE * 7.5)) / RATE
    x = np.zeros_like(t)
    stiffness = .000135 + .00008 * (f / 440) ** 2
    for k, amp in enumerate([1, .69, .38, .215, .125, .064, .029, .012, .018, .026, .014, .008], 1):
        harmonic = k * f * np.sqrt(1 + stiffness * (k * k - 1))
        decay = (f / 220) ** .36 * (.43 + .11 * k + .053 * k * k)
        beating = .69 + .31 * np.cos(2 * np.pi * harmonic * .00093 * t)
        env = .65 * np.exp(-t * decay) + .35 * np.exp(-t * (decay * 2 + 9))
        x += amp * env * beating * np.cos(2 * np.pi * harmonic * t + .13 * k ** 1.7)
    hammer = signal.sosfilt(signal.butter(2, [100, 2150], "bandpass", fs=RATE, output="sos"), rng.standard_normal(len(t)))
    x += .41 * hammer * np.exp(-t * 52)
    x *= (1 - np.exp(-t / .0035)) * (1 - np.exp(-t / .0011))
    return x.astype("float32")


def piano(duration: float, seed: int = 132) -> np.ndarray:
    """Stereo float32 at RATE, `duration` seconds long, at -23 dBFS RMS."""
    rng = np.random.default_rng(seed)
    n = round(RATE * duration)
    stereo = np.zeros((n, 2), dtype=np.float32)

    def strike(start, m, level, hold):
        first = round((start + rng.normal(0, .014)) * RATE)
        if first >= n:
            return
        length = min(n - first, round(RATE * (hold + .68)), len(key(m)))
        samples = key(m)[:length].copy()
        tail = np.clip((np.arange(length) / RATE - hold) / .68, 0, 1)
        samples *= np.exp(-7 * tail) * level * rng.uniform(.94, 1.05)
        pan = np.clip((m - 57) / 68, -.32, .32)
        stereo[first:first + length] += samples[:, None] * np.sqrt([.5 - pan, .5 + pan])

    count = max(1, ceil((duration - 3) / 4))
    for i in range(count):
        bass, inner, upper = BARS[-1] if i == count - 1 else BARS[i % (len(BARS) - 1)]
        start = .18 + 4 * i + .055 * np.sin(i * 1.7)
        hold = 6.9 if i == count - 1 else 3.94
        strike(start, bass, .43, hold)
        strike(start + (.115 if i % 3 == 0 else .83), inner, .37, hold - .36)
        for j, (offset, m) in enumerate(upper):
            strike(start + offset, m, .78 if j == 0 else .66, hold - offset + .06)

    # soft stereo reflections with a short predelay and a two-second tail
    dry = stereo.mean(axis=1)
    for ch in range(2):
        t = np.arange(RATE * 3) / RATE
        ir = rng.standard_normal(len(t)) * np.exp(-t * 3.1)
        ir[t < .025] = 0
        ir = signal.sosfilt(signal.butter(2, 3400, fs=RATE, output="sos"), ir)
        ir *= .21 / np.linalg.norm(ir)
        stereo[:, ch] += signal.oaconvolve(dry, ir, mode="full")[:n]
    stereo = signal.sosfilt(signal.butter(2, 55, fs=RATE, output="sos"), stereo, axis=0)
    fade = min(n, RATE * 3)
    stereo[-fade:] *= np.linspace(1, 0, fade)[:, None] ** 1.7
    stereo *= 10 ** (-23 / 20) / np.sqrt(np.mean(stereo ** 2))
    return stereo.astype("float32")


def write(path, duration: float):
    wavfile.write(path, RATE, piano(duration))
