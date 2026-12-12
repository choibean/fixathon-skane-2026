"""Generate Peakwise's original score and timed sound effects."""

import argparse
from pathlib import Path
import subprocess
import tempfile
import wave

import numpy as np


RATE = 48_000
DURATION = 59
TAU = np.pi * 2
RNG = np.random.default_rng(38)
MIX = np.zeros((RATE * DURATION, 2))


def timebase(length):
    return np.arange(round(length * RATE)) / RATE


def frequency(note):
    return 440 * 2 ** ((note - 69) / 12)


def envelope(t, attack, release):
    return np.minimum(t / attack, 1) * np.minimum((t[-1] - t) / release, 1)


def add(at, samples, gain, pan=0):
    start = round(at * RATE)
    count = min(len(samples), len(MIX) - start)
    if count > 0:
        angle = (pan + 1) * np.pi / 4
        MIX[start:start + count] += samples[:count, None] * gain * np.array([np.cos(angle), np.sin(angle)])


def pad(at, length, notes, gain):
    t = timebase(length)
    for index, note in enumerate(notes):
        pitch = frequency(note)
        phase = TAU * pitch * t
        swell = envelope(t, .5, .76)
        left = np.sin(phase + .3 * np.sin(TAU * .26 * t))
        right = np.sin(phase * 1.002 + .3 * np.sin(TAU * .31 * t))
        partial = .18 * np.sin(2 * phase) + .09 * np.sin(3 * phase)
        add(at, (left + partial) * swell, gain, -.64 + index * .19)
        add(at, (right + partial) * swell, gain * .74, .57 - index * .17)


def pluck(at, note, gain, pan, length=.72):
    t = timebase(length)
    phase = TAU * frequency(note) * t
    struck = np.sin(phase + .45 * np.sin(phase * 2) * np.exp(-14 * t))
    overtone = .18 * np.sin(phase * 2.003) * np.exp(-5 * t)
    sound = (struck + overtone) * np.exp(-4.7 * t) * envelope(t, .012, .12)
    add(at, sound, gain, pan)
    add(at + .25, sound, .19 * gain, -pan)
    add(at + .50, sound, .09 * gain, pan)


def bass(at, note, gain):
    t = timebase(.47)
    phase = TAU * frequency(note) * t
    tone = np.sin(phase) + .24 * np.sin(phase * 2) + .09 * np.sin(phase * 3)
    add(at, tone * envelope(t, .022, .14) * np.exp(-3.2 * t), gain)


def kick(at, gain):
    t = timebase(.37)
    phase = TAU * (48 * t + 5.6 * (1 - np.exp(-24 * t)))
    add(at, np.sin(phase) * np.exp(-11 * t) * envelope(t, .006, .06), gain)


def tick(at, gain, pan=0, length=.12):
    t = timebase(length)
    noise = np.diff(RNG.normal(0, .35, len(t) + 1))
    add(at, noise * np.exp(-t * 29) * envelope(t, .007, .045), gain, pan)


def sweep(at, length, gain):
    t = timebase(length)
    noise = RNG.normal(0, 1, len(t))
    air = np.convolve(noise, np.hanning(81) / 40, mode="same")
    rise = np.sin(np.pi * (t / length) ** 2) * envelope(t, .07, .14)
    add(at, air * rise, gain, -.32)
    add(at + .029, air * rise, gain * .78, .48)


CHORDS = (
    (38, (50, 57, 60, 64, 65)),
    (34, (53, 57, 60, 62, 65)),
    (41, (53, 57, 60, 64, 67)),
    (36, (52, 55, 60, 62, 67)),
)


def write_score(glass=False):
    for bar in range(27):
        start = bar * 2
        root, chord = CHORDS[bar % len(CHORDS)]
        verse = 15.5 <= start < 38.5
        pad(start, 2.72, chord, .013 if verse else .021)
        bass(start, root, .107 if verse else .14)
        bass(start + 1.25, root + (12 if bar % 2 else 0), .075)
        kick(start, .24 if verse else .33)
        kick(start + 1, .17 if verse else .24)
        if bar > 1:
            for position in (.25, .75, 1.25, 1.75):
                tick(start + position, .055 if verse else .081, -.24 if position < 1 else .27)
        notes = [chord[index] + 12 for index in (1, 3, 2, 4)]
        for index, (position, note) in enumerate(zip((.0, .5, .875, 1.5), notes)):
            if not verse or index in (0, 3):
                pluck(start + position, note, .06 if verse else .094, (-1) ** index * .4)

    cuts = (5.5, 11, 15.5, 21, 26.5, 32.5, 38.5)
    cuts += (43.5, 50, 55) if glass else (46.5, 54)
    for cut in cuts:
        sweep(cut - .39, .57, .26)
        kick(cut, .25)
    pluck(1.95, 81, .10, .36)
    if glass:
        for at, root in ((5.9, 77), (11.4, 76), (39.0, 81), (44.0, 79), (50.5, 77), (55.0, 81)):
            for index, interval in enumerate((0, 7, 12)):
                pluck(at + index * .13, root + interval, .072 - index * .014, -.46 + index * .39)
    else:
        for month in range(12):
            at = 5.5 + .56 + month * .105
            tick(at, .064, (month - 5.5) / 10)
    for at in (28.05, 29.85, 31.65):
        sweep(at - .23, .42, .17)
    for index, note in enumerate((69, 72, 76, 79, 84)):
        pluck(39.16 + .14 * index, note, .074, -.4 + .2 * index)
    pluck(49.18, 81, .12, .26)

    pad(54, 4.99, (41, 53, 57, 60, 64, 67), .024)
    bass(54, 41, .12)
    for at, note, pan in ((54.16, 69, -.24), (54.44, 72, .12), (54.85, 77, .35), (55.54, 81, .08)):
        pluck(at, note, .105, pan, 1.65)

    t = timebase(DURATION)
    fade = np.minimum(t / .16, 1) * np.minimum((DURATION - t) / 1.08, 1)
    master = .91 * np.tanh(1.85 * MIX) * fade[:, None]
    filename = "peakwise-glass-score.m4a" if glass else "peakwise-score.m4a"
    output = Path(__file__).parent / "public" / filename
    output.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as temp_dir:
        recording = Path(temp_dir) / "score.wav"
        with wave.open(str(recording), "wb") as file:
            file.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
            file.writeframes((master * 32767).astype("<i2").tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(recording),
                        "-af", "volume=2.2dB", "-c:a", "aac", "-b:a", "256k", str(output)], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--glass", action="store_true", help="Generate the liquid-glass cut's score")
    write_score(glass=parser.parse_args().glass)
