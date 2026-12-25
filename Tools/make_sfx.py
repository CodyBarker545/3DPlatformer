"""Synthesizes the game's first sound effects into Game/Assets/Audio/Sfx.

    python Tools/make_sfx.py            write every WAV
    python Tools/make_sfx.py --report   write, then print peak, level, length and edge samples

Everything here is made from noise, decaying sine "modes" and swept tones: no recordings,
no downloads. Seeded, so a run gives the same files. Names are <sound>_<take>.wav; loops are
<sound>_loop.wav. The game picks them up by name (Game/Scripts/Audio/SoundBank.cs).
"""
import sys
import wave
import zlib
from pathlib import Path

import numpy as np
from scipy import signal

RATE = 44100
OUT = Path(__file__).resolve().parent.parent / "Game" / "Assets" / "Audio" / "Sfx"
rng = np.random.default_rng(0)


# ---------------------------------------------------------------- building blocks
def n_of(seconds):
    return int(seconds * RATE)


def t_of(seconds):
    return np.arange(n_of(seconds)) / RATE


def vary(value, spread=0.1):
    return value * (1 + rng.uniform(-spread, spread))


def noise(seconds):
    return rng.uniform(-1, 1, n_of(seconds))


def filt(x, kind, freq, order=2):
    return signal.sosfilt(signal.butter(order, freq, kind, fs=RATE, output="sos"), x)


def lp(x, f, order=2):
    return filt(x, "lowpass", f, order)


def hp(x, f, order=2):
    return filt(x, "highpass", f, order)


def bp(x, lo, hi, order=2):
    return filt(x, "bandpass", [lo, hi], order)


def decay(seconds, tau, attack=0.002):
    t = t_of(seconds)
    return np.minimum(1, t / max(attack, 1e-4)) * np.exp(-t / tau)


def swell(seconds, peak=0.4, power=1.5):
    """Rises to 1 at `peak` of the way through and falls back to 0."""
    u = np.linspace(0, 1, n_of(seconds))
    return np.where(u < peak, u / peak, (1 - u) / (1 - peak)) ** power


def curve(seconds, points):
    """Value over time from (share of length, value) pairs."""
    u = np.linspace(0, 1, n_of(seconds))
    xs, ys = zip(*points)
    return np.interp(u, xs, ys)


def tone(freq, harmonics=(1.0,)):
    """A sine following a per-sample frequency, with optional overtones."""
    phase = 2 * np.pi * np.cumsum(freq) / RATE
    return sum(a * np.sin(phase * (i + 1)) for i, a in enumerate(harmonics))


def modes(seconds, partials):
    """A struck object: (frequency, decay time, level) for each mode of vibration."""
    t = t_of(seconds)
    out = sum(a * np.exp(-t / d) * np.sin(2 * np.pi * f * t + rng.uniform(0, 0.3)) for f, d, a in partials)
    return out * np.minimum(1, t / 0.001)


def wood(f, seconds=0.18, ring=0.035):
    f = vary(f, 0.08)
    return modes(seconds, [(f, ring, 1.0), (f * 2.57, ring * 0.55, 0.5), (f * 4.9, ring * 0.3, 0.22)])


def metal(f, seconds=0.3, ring=0.08):
    f = vary(f, 0.06)
    return modes(seconds, [(f, ring, 1.0), (f * 1.83, ring * 0.8, 0.7), (f * 2.92, ring * 0.6, 0.5),
                           (f * 4.11, ring * 0.45, 0.35), (f * 5.4, ring * 0.3, 0.2)])


def resonant(x, freq, q):
    """Band filter whose centre follows a per-sample frequency (state variable filter)."""
    low = band = 0.0
    out = np.empty_like(x)
    damp = 1.0 / q
    f = 2 * np.sin(np.pi * np.minimum(freq, RATE / 7) / RATE)
    for i in range(len(x)):
        low += f[i] * band
        high = x[i] - low - damp * band
        band += f[i] * high
        out[i] = band
    return out * damp


def bubble(seconds, f0, f1, tau):
    """A wet pop: a short tone that sweeps in pitch."""
    u = np.linspace(0, 1, n_of(seconds))
    return tone(f0 * (f1 / f0) ** u) * decay(seconds, tau, 0.001)


def squeak(seconds, freq_points, rough=60.0, bright=0.35):
    """Rubber rubbed on something: a pitched tone that sticks and slips."""
    f = curve(seconds, freq_points) * (1 + 0.012 * lp(noise(seconds), 90) * 20)
    body = tone(f, (1.0, bright, bright * 0.5, bright * 0.2))
    slip = 0.65 + 0.35 * np.clip(lp(noise(seconds), rough) * 12, -1, 1)
    return body * slip


def spring(seconds, f0, f1, wobble=22.0, depth=0.12, tau=0.12, harmonics=(1.0, 0.45, 0.2)):
    """A boing: pitch glides from f0 to f1 and quivers as it dies."""
    t = t_of(seconds)
    f = f0 + (f1 - f0) * (1 - np.exp(-t / (seconds * 0.3)))
    f = f * (1 + depth * np.sin(2 * np.pi * wobble * t) * np.exp(-t / (seconds * 0.5)))
    return tone(f, harmonics) * decay(seconds, tau, 0.004)


def mix(*parts):
    """Adds (start seconds, level, samples) parts into one buffer."""
    end = max(n_of(at) + len(x) for at, _, x in parts)
    out = np.zeros(end)
    for at, level, x in parts:
        peak = np.max(np.abs(x))
        if peak > 0:
            out[n_of(at):n_of(at) + len(x)] += level * x / peak
    return out


def slap(seconds=0.09, bright=2600, tau=0.018):
    """A small damp palm or foot hitting a board."""
    return lp(hp(noise(seconds), 180), vary(bright, 0.15)) * decay(seconds, vary(tau, 0.2), 0.001)


def whoosh(seconds, f_points, q=1.6, peak=0.45):
    return resonant(noise(seconds), curve(seconds, f_points), q) * swell(seconds, peak)


def seamless(x, overlap=0.15):
    """Fades the tail into the head so the loop has no seam."""
    k = n_of(overlap)
    fade = np.sqrt(np.linspace(0, 1, k))
    out = x[:-k].copy()
    out[:k] = out[:k] * fade + x[-k:] * fade[::-1]
    return out


# ---------------------------------------------------------------- the frog
def step():
    return mix((0, 1.0, slap()), (0.002, 0.55, wood(vary(175, 0.12), 0.12, 0.022)),
               (vary(0.012, 0.4), 0.18, bubble(0.03, vary(500), vary(1100), 0.008)))


def jump():
    f = vary(230, 0.12)
    return mix((0, 0.9, spring(0.22, f, f * 2.3, wobble=vary(26), depth=0.07, tau=0.07)),
               (0, 0.35, slap(0.07, 2000, 0.012)),
               (0.01, 0.3, whoosh(0.16, [(0, 500), (1, 1700)])),
               (0, 0.45, bubble(0.05, 250, 700, 0.015)))


def long_jump():
    f = vary(150, 0.1)
    return mix((0, 0.9, spring(0.38, f, f * 2.6, wobble=vary(19), depth=0.1, tau=0.13)),
               (0, 0.4, slap(0.08, 1800, 0.015)),
               (0.02, 0.65, whoosh(0.4, [(0, 350), (0.5, 1600), (1, 700)], 1.8)))


def somersault():
    f = vary(520, 0.1)
    wheep = tone(curve(0.34, [(0, f), (0.6, f * 2.0), (1, f * 1.55)]), (1.0, 0.18)) * swell(0.34, 0.35)
    spin = whoosh(0.46, [(0, 400), (0.25, 1400), (0.45, 600), (0.7, 1900), (1, 700)], 2.2)
    spin *= 0.65 + 0.35 * np.sin(2 * np.pi * 7 * t_of(0.46))
    return mix((0, 0.45, slap(0.07, 2200, 0.012)), (0.02, 0.55, wheep), (0, 0.8, spin))


def air_dash():
    flap = whoosh(0.26, [(0, 900), (0.3, 2600), (1, 600)], 1.4, 0.2)
    flap *= 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * vary(34) * t_of(0.26)))
    return mix((0, 0.9, whoosh(0.3, [(0, 500), (0.35, vary(2100)), (1, 500)], 1.7, 0.25)),
               (0, 0.45, lp(flap, 3500)), (0, 0.25, bubble(0.05, 300, 900, 0.014)))


def land_soft():
    return mix((0, 1.0, lp(noise(0.12), vary(1400, 0.2)) * decay(0.12, 0.025, 0.002)),
               (0, 0.8, wood(vary(120), 0.16, 0.035)),
               (0.012, 0.3, bubble(0.05, vary(420), vary(900), 0.012)),
               (vary(0.03, 0.3), 0.2, slap(0.05, 2200, 0.008)))


def land_hard():
    thud = tone(curve(0.3, [(0, vary(130)), (0.3, 62), (1, 50)]), (1.0, 0.25)) * decay(0.3, 0.075, 0.002)
    splat = bp(noise(0.22), 250, 3200) * decay(0.22, 0.045, 0.002)
    return mix((0, 1.0, thud), (0, 0.85, splat), (0.004, 0.7, wood(vary(90), 0.3, 0.07)),
               (0.035, 0.25, bubble(0.07, 350, 800, 0.018)), (0.06, 0.15, wood(vary(240), 0.14, 0.02)))


def wall_kick():
    f = vary(330, 0.1)
    return mix((0, 0.9, slap(0.08, 2800, 0.016)), (0, 0.6, wood(vary(210), 0.15, 0.028)),
               (vary(0.028, 0.2), 0.75, slap(0.08, 3200, 0.014)),
               (vary(0.028, 0.2), 0.45, wood(vary(260), 0.13, 0.025)),
               (0.035, 0.6, spring(0.2, f, f * 2.0, wobble=vary(30), depth=0.06, tau=0.06)))


def skid():
    f = vary(950, 0.12)
    s = squeak(0.24, [(0, f * 1.25), (0.4, f), (1, f * 0.7)], rough=45) * swell(0.24, 0.15, 1.0)
    return mix((0, 0.55, s), (0, 0.6, bp(noise(0.24), 700, 4200) * swell(0.24, 0.2)))


def ledge_grab():
    return mix((0, 1.0, slap(0.08, 2400, 0.015)), (0, 0.7, wood(vary(195), 0.18, 0.04)),
               (vary(0.022, 0.3), 0.7, slap(0.08, 2100, 0.014)),
               (0.035, 0.25, squeak(0.1, [(0, 620), (1, 430)]) * swell(0.1, 0.3)))


def ledge_climb():
    f = vary(300, 0.08)
    creak = squeak(0.3, [(0, f), (0.7, f * 1.7), (1, f * 1.5)], rough=38, bright=0.6) * swell(0.3, 0.55)
    return mix((0, 0.5, lp(creak, 2600)), (0.02, 0.4, lp(noise(0.25), 1100) * swell(0.25, 0.4)),
               (0.3, 0.7, slap(0.09, 1700, 0.02)), (0.3, 0.45, wood(vary(150), 0.14, 0.03)))


def tongue_shot():
    stretch = squeak(0.13, [(0, vary(350)), (1, vary(1400))], rough=110, bright=0.25) * swell(0.13, 0.7, 1.0)
    return mix((0, 0.9, bubble(0.045, vary(700), vary(220), 0.012)),
               (0, 0.55, hp(noise(0.02), 2000) * decay(0.02, 0.004, 0.0005)),
               (0.008, 0.7, whoosh(0.14, [(0, 800), (1, vary(3600))], 2.0, 0.6)),
               (0.01, 0.4, stretch))


def tongue_stick():
    suck = resonant(noise(0.14), curve(0.14, [(0, 1500), (0.35, 380), (1, 620)]), 4.5) * decay(0.14, 0.045, 0.002)
    return mix((0, 1.0, bubble(0.09, vary(520), vary(130), 0.028)), (0, 0.8, suck),
               (0.004, 0.6, slap(0.06, 2000, 0.01)), (vary(0.045, 0.2), 0.35, bubble(0.05, vary(260), vary(640), 0.012)))


def tongue_pull_loop():
    """A stretched rubber band creaking: stick-slip pulses ringing through two resonances."""
    seconds = 1.0
    pulses = np.zeros(n_of(seconds))
    at = 0.0
    while at < seconds - 0.001:
        pulses[n_of(at)] = rng.uniform(0.5, 1.0)
        at += rng.uniform(0.85, 1.15) / 52.0
    creak = resonant(pulses, np.full_like(pulses, 640.0), 9) + 0.6 * resonant(pulses, np.full_like(pulses, 1150.0), 11)
    air = bp(noise(seconds), 500, 2200) * 0.12 * np.max(np.abs(creak))
    return seamless(lp(creak + air, 4000), 0.18)


def tongue_miss():
    f = vary(330, 0.1)
    flop = tone(curve(0.2, [(0, f), (1, f * 0.42)]), (1.0, 0.5, 0.2)) * swell(0.2, 0.18, 1.2)
    flop *= 0.55 + 0.45 * np.sin(2 * np.pi * vary(27) * t_of(0.2))
    return mix((0, 0.8, lp(flop, 1600)), (0.11, 0.55, slap(0.07, 1500, 0.015)),
               (0.14, 0.3, slap(0.05, 1300, 0.01)))


def tongue_empty():
    """A small dry lip pop: he tried, and there is no shot left."""
    f = vary(420, 0.06)
    pop = tone(curve(0.06, [(0, f), (1, f * 0.55)]), (1.0, 0.3)) * swell(0.06, 0.1, 1.4)
    return mix((0, 0.7, pop), (0.005, 0.3, slap(0.03, 1400, 0.006)))


def tongue_slip():
    """Squeaky boing-skid: unmistakably 'that will not hold'."""
    f = vary(760, 0.08)
    s = squeak(0.18, [(0, f), (0.3, f * 1.9), (1, f * 1.1)], rough=80, bright=0.2) * swell(0.18, 0.25, 1.0)
    return mix((0, 0.6, slap(0.05, 3000, 0.008)), (0.012, 0.7, s),
               (0.11, 0.7, spring(0.28, 420, 190, wobble=vary(17), depth=0.2, tau=0.09)))


def tongue_return():
    slurp = resonant(noise(0.11), curve(0.11, [(0, 500), (1, vary(2100))]), 5) * swell(0.11, 0.75, 1.0)
    slurp *= 0.7 + 0.3 * np.sin(2 * np.pi * 45 * t_of(0.11))
    return mix((0, 0.8, slurp), (0.1, 0.7, bubble(0.045, vary(380), vary(900), 0.01)),
               (0.135, 0.35, slap(0.03, 2600, 0.005)))


def zip_to():
    f = vary(280, 0.08)
    rise = squeak(0.32, [(0, f), (1, f * 3.2)], rough=70, bright=0.3) * swell(0.32, 0.75, 1.0)
    return mix((0, 0.8, bubble(0.08, 500, 140, 0.025)), (0.02, 0.55, rise),
               (0.02, 0.7, whoosh(0.34, [(0, 500), (1, 2800)], 2.0, 0.75)))


def bounce():
    f = vary(170, 0.08)
    return mix((0, 0.8, wood(vary(230), 0.14, 0.025)), (0, 0.5, slap(0.06, 2500, 0.01)),
               (0.008, 1.0, spring(0.34, f, f * 2.5, wobble=vary(21), depth=0.18, tau=0.11)))


def hurt():
    """Comic squawk-ribbit, never a cry of pain."""
    f = vary(410, 0.12)
    squawk = tone(curve(0.26, [(0, f), (0.25, f * 1.6), (1, f * 0.75)]), (1.0, 0.6, 0.35, 0.2))
    squawk *= (0.45 + 0.55 * (np.sin(2 * np.pi * vary(31) * t_of(0.26)) > 0)) * swell(0.26, 0.2, 1.0)
    return mix((0, 0.55, slap(0.08, 2000, 0.02)), (0, 0.4, wood(130, 0.15, 0.03)), (0.015, 0.9, lp(squawk, 2800)))


def stick_thump():
    """The ugly stick: boot on the boards, with the caps shaking."""
    return mix((0, 1.0, wood(vary(95), 0.2, 0.05)), (0, 0.5, lp(noise(0.08), 900) * decay(0.08, 0.018)),
               (0.006, 0.28, metal(vary(2300), 0.2, 0.05)), (0.022, 0.18, metal(vary(3100), 0.16, 0.04)),
               (0.035, 0.12, hp(noise(0.07), 3500) * decay(0.07, 0.02)))


def stick_hit():
    return mix((0, 1.0, wood(vary(540, 0.04), 0.12, 0.022)), (0, 0.45, slap(0.03, 5000, 0.005)),
               (0.004, 0.22, metal(vary(2700), 0.18, 0.045)), (0.018, 0.12, metal(vary(3600), 0.12, 0.03)))


def tap():
    return mix((0, 0.9, wood(vary(300, 0.15), 0.1, 0.018)), (0, 0.7, slap(0.05, 3200, 0.008)))


# ---------------------------------------------------------------- swinging
TWANG_NOTE = 196.0  # G. FrogSounds raises it in pentatonic steps along a chain, so keep every take exactly on it.


def swing_catch():
    """A palm-sized wet slap with a smack of suction: the bright front of a catch. No pitch of its own."""
    suck = resonant(noise(0.09), curve(0.09, [(0, vary(2600)), (0.4, vary(900)), (1, 1300)]), 3.5) * decay(0.09, 0.022, 0.001)
    return mix((0, 1.0, slap(0.07, 5200, 0.009)), (0, 0.7, suck),
               (0.002, 0.45, bubble(0.04, vary(900), vary(330), 0.009)),
               (vary(0.02, 0.3), 0.3, slap(0.04, 3800, 0.006)))


def swing_twang():
    """A plucked rubber band, with a tiny ting from the ring. A touch sharp at the pluck, then true."""
    seconds = 0.55
    t = t_of(seconds)
    f = TWANG_NOTE * (1 + vary(0.07, 0.15) * np.exp(-t / 0.025)
                      + 0.012 * np.sin(2 * np.pi * vary(13) * t) * np.exp(-t / 0.18))
    band = tone(f, (1.0, vary(0.75), vary(0.45), vary(0.3), 0.16, 0.08)) * decay(seconds, vary(0.14, 0.08), 0.003)
    bright = tone(f * 3, (1.0, 0.0, 0.3)) * decay(seconds, 0.035, 0.001)
    ting = modes(0.3, [(TWANG_NOTE * 8, 0.07, 1.0), (TWANG_NOTE * 16, 0.03, 0.3)])
    return mix((0, 1.0, band), (0, 0.3, bright), (0.004, vary(0.13), ting))


def swing_stretch_loop():
    """Rubber paying out: quick stick-slip chatter, higher and busier than the pull's creak."""
    seconds = 0.8
    pulses = np.zeros(n_of(seconds))
    at = 0.0
    while at < seconds - 0.001:
        pulses[n_of(at)] = rng.uniform(0.6, 1.0)
        at += rng.uniform(0.92, 1.08) / 95.0
    x = resonant(pulses, np.full_like(pulses, 880.0), 7) + 0.6 * resonant(pulses, np.full_like(pulses, 1650.0), 9)
    return seamless(lp(x, 4200), 0.12)


def swing_whoosh_loop():
    """Air past a small frog. Steady on purpose: the game shapes it, so nothing repeats to the ear."""
    seconds = 3.4
    body = resonant(noise(seconds), np.full(n_of(seconds), 560.0), 1.1)
    air = bp(noise(seconds), 900, 2600) * 0.12
    return seamless(lp(body + air, 2400), 0.4)


def swing_creak():
    """The tongue taking his weight at the top of a swing: a small, short rubber creak."""
    f = vary(300, 0.15)
    bend = 1.35 if rng.uniform() < 0.5 else 0.74
    s = squeak(vary(0.17, 0.15), [(0, f), (1, f * bend)], rough=34, bright=0.55)
    s *= np.sin(np.pi * np.linspace(0, 1, len(s))) ** 1.5
    return lp(s, 1700)


def swing_release():
    """Unstick, and the rubber throws him: a fat rising boing."""
    f = vary(205, 0.06)
    return mix((0, 0.55, bubble(0.04, vary(260), vary(820), 0.011)), (0, 0.3, slap(0.04, 2600, 0.007)),
               (0.006, 1.0, spring(0.42, f, f * 2.7, wobble=vary(17), depth=0.16, tau=0.13)))


def swing_fly():
    """The air he flies off into."""
    return whoosh(vary(0.6, 0.08), [(0, 450), (0.3, vary(1900)), (1, 500)], 1.5, 0.28)


# ---------------------------------------------------------------- robots
def clock_notice():
    """Alarm-clock 'what?!': two bell dings and a rising spring."""
    f = vary(1250, 0.04)
    return mix((0, 0.8, metal(f, 0.2, 0.06)), (0.09, 1.0, metal(f * 1.26, 0.35, 0.1)),
               (0.05, 0.55, spring(0.3, 260, 640, wobble=24, depth=0.14, tau=0.1)))


def clock_tick():
    return mix((0, 1.0, wood(vary(760, 0.1), 0.06, 0.01)), (0, 0.45, metal(vary(1900), 0.07, 0.015)),
               (0, 0.3, hp(noise(0.012), 3000) * decay(0.012, 0.003, 0.0005)))


def lamp_hum_loop():
    """A toy propeller: soft chopped air over a small motor."""
    seconds = 1.5
    t = t_of(seconds)
    chop = 0.55 + 0.45 * np.sin(2 * np.pi * 18 * t) ** 3
    air = bp(noise(seconds), 250, 1500) * chop
    motor = tone(np.full(len(t), 96.0), (1.0, 0.5, 0.3, 0.15)) * (0.8 + 0.2 * np.sin(2 * np.pi * 18 * t))
    x = seamless(0.8 * air / np.max(np.abs(air)) + 0.45 * motor / np.max(np.abs(motor)), 1.5 - 4 / 3)
    return x


def lamp_startle():
    f = vary(500, 0.06)
    hoot = tone(curve(0.3, [(0, f), (0.3, f * 2.1), (0.55, f * 1.5), (1, f * 1.9)]), (1.0, 0.3, 0.12)) * swell(0.3, 0.2, 1.0)
    return mix((0, 0.8, hoot), (0, 0.45, spring(0.3, 180, 520, wobble=28, depth=0.2, tau=0.09)),
               (0.02, 0.35, metal(vary(1600), 0.2, 0.05)))


def stamp_heave():
    f = vary(120, 0.08)
    groan = squeak(0.75, [(0, f), (0.75, f * 2.4), (1, f * 2.5)], rough=22, bright=0.7) * swell(0.75, 0.8, 1.0)
    clicks = [(0.1 + 0.55 * (i / 7) ** 0.8, 0.45, wood(vary(520 + 45 * i, 0.04), 0.05, 0.009)) for i in range(8)]
    return mix((0, 0.65, lp(groan, 1800)), *clicks)


def stamp_smack():
    thud = tone(curve(0.45, [(0, vary(120)), (0.25, 55), (1, 42)]), (1.0, 0.3)) * decay(0.45, 0.12, 0.002)
    return mix((0, 1.0, thud), (0, 0.8, lp(noise(0.3), 2500) * decay(0.3, 0.05, 0.001)),
               (0, 0.75, wood(vary(70), 0.45, 0.11)), (0.006, 0.45, wood(vary(330), 0.2, 0.035)),
               (0.02, 0.25, metal(vary(700), 0.45, 0.13)))


def stamp_wave():
    """The ring of dust rushing outward for about a second."""
    body = resonant(noise(1.0), curve(1.0, [(0, 160), (0.3, 750), (1, 300)]), 1.3) * swell(1.0, 0.18, 1.3)
    grit = hp(noise(1.0), 2500) * swell(1.0, 0.25, 2.0) * (lp(noise(1.0), 40) * 12).clip(0, 1)
    return mix((0, 1.0, body), (0, 0.22, grit))


def stamp_block():
    f = vary(620, 0.06)
    return mix((0, 1.0, wood(f * 0.45, 0.2, 0.04)), (0, 0.6, metal(f, 0.35, 0.09)),
               (0.05, 0.4, spring(0.22, 300, 210, wobble=30, depth=0.2, tau=0.07)))


def robot_burst():
    """A pop, then springs, cogs and bolts raining down. Cheerful, not an explosion."""
    parts = [(0, 1.0, bubble(0.14, vary(320), 70, 0.045)),
             (0, 0.8, lp(noise(0.18), 3000) * decay(0.18, 0.035, 0.001)),
             (0.02, 0.6, spring(0.55, vary(230), vary(520), wobble=vary(20), depth=0.3, tau=0.17)),
             (0.08, 0.4, spring(0.45, vary(620), vary(330), wobble=vary(27), depth=0.25, tau=0.12))]
    for _ in range(14):
        at = 0.05 + rng.uniform(0, 1) ** 1.6 * 0.75
        fade = 1 - at * 0.8
        if rng.uniform() < 0.6:
            parts.append((at, 0.4 * fade, metal(rng.uniform(900, 2600), 0.14, 0.03)))
        else:
            parts.append((at, 0.45 * fade, wood(rng.uniform(300, 800), 0.09, 0.018)))
    return mix(*parts)


# ---------------------------------------------------------------- world
def mote():
    f = vary(1180, 0.01)
    return mix((0, 1.0, metal(f, 0.3, 0.07)), (0, 0.35, wood(f * 0.5, 0.08, 0.015)),
               (0.055, 0.7, modes(0.3, [(f * 1.5, 0.09, 1.0), (f * 3.0, 0.04, 0.25)])))


def squeezebox(freq, seconds):
    """Two reeds a few cents apart, the button accordion's shimmer."""
    f = np.full(n_of(seconds), freq)
    reeds = sum(tone(f * d, (1.0, 0.55, 0.4, 0.22, 0.14, 0.08)) for d in (0.996, 1.006))
    u = np.linspace(0, 1, len(f))
    return lp(reeds, 3500) * np.minimum(1, u / 0.08) * np.minimum(1, (1 - u) / 0.3)


def checkpoint():
    return mix((0, 0.7, squeezebox(392.0, 0.16)), (0, 0.45, squeezebox(493.88, 0.16)),
               (0.17, 0.8, squeezebox(587.33, 0.45)), (0.17, 0.55, squeezebox(783.99, 0.45)),
               (0.17, 0.3, wood(240, 0.12, 0.025)))


def wharf_water_loop():
    seconds = 9.0
    bed = lp(noise(seconds), 420) * (0.6 + 0.4 * np.sin(2 * np.pi * t_of(seconds) / 4.2))
    out = 0.55 * bed / np.max(np.abs(bed))
    at = 0.3
    while at < seconds - 0.6:
        lap = resonant(noise(0.5), curve(0.5, [(0, vary(350, 0.3)), (0.5, vary(900, 0.3)), (1, 400)]), 2.5) * swell(0.5, 0.35)
        start = n_of(at)
        out[start:start + len(lap)] += rng.uniform(0.3, 0.8) * lap / np.max(np.abs(lap))
        for _ in range(rng.integers(0, 4)):
            plip = bubble(0.05, rng.uniform(300, 600), rng.uniform(800, 1500), 0.012)
            s = start + n_of(rng.uniform(0.1, 0.4))
            out[s:s + len(plip)] += 0.18 * plip
        at += rng.uniform(0.7, 1.6)
    return seamless(out, 1.0)


def wharf_wind_loop():
    seconds = 11.0
    t = t_of(seconds)
    centre = 420 + 170 * np.sin(2 * np.pi * t / 5.0) + 90 * np.sin(2 * np.pi * t / 2.5 + 1)
    gust = resonant(noise(seconds), centre, 1.1) * (0.7 + 0.3 * np.sin(2 * np.pi * t / 10.0))
    return seamless(gust, 1.0)


# name: (maker, takes, peak dBFS). Takes of 0 marks a loop.
SOUNDS = {
    "step": (step, 6, -9), "jump": (jump, 4, -8), "long_jump": (long_jump, 3, -7),
    "somersault": (somersault, 3, -8), "air_dash": (air_dash, 3, -8),
    "land_soft": (land_soft, 4, -7), "land_hard": (land_hard, 3, -4),
    "wall_kick": (wall_kick, 3, -6), "skid": (skid, 3, -11),
    "slide": (lambda: seamless(bp(noise(1.2), 350, 2600) * (0.75 + 0.25 * np.clip(lp(noise(1.2), 14) * 25, -1, 1))), 0, -14),
    "wall_slide": (lambda: seamless(lp(squeak(0.9, [(0, 520), (0.5, 470), (1, 520)], rough=30), 2200)
                                    + 1.4 * bp(noise(0.9), 500, 2500)), 0, -14),
    "ledge_grab": (ledge_grab, 3, -7), "ledge_climb": (ledge_climb, 2, -10),
    "tongue_shot": (tongue_shot, 4, -6), "tongue_stick": (tongue_stick, 4, -5),
    "tongue_pull": (tongue_pull_loop, 0, -13), "tongue_miss": (tongue_miss, 3, -10),
    "tongue_empty": (tongue_empty, 2, -16), "tongue_slip": (tongue_slip, 3, -8), "tongue_return": (tongue_return, 3, -12),
    "zip": (zip_to, 3, -7), "bounce": (bounce, 3, -6), "hurt": (hurt, 4, -8),
    "stick_thump": (stick_thump, 3, -7), "stick_hit": (stick_hit, 4, -10), "tap": (tap, 4, -12),
    "swing_catch": (swing_catch, 4, -6), "swing_twang": (swing_twang, 3, -8),
    "swing_stretch": (swing_stretch_loop, 0, -14), "swing_whoosh": (swing_whoosh_loop, 0, -10),
    "swing_creak": (swing_creak, 4, -14), "swing_release": (swing_release, 4, -6),
    "swing_fly": (swing_fly, 3, -8),
    "clock_notice": (clock_notice, 2, -6), "clock_tick": (clock_tick, 4, -10),
    "lamp_hum": (lamp_hum_loop, 0, -14), "lamp_startle": (lamp_startle, 2, -7),
    "stamp_heave": (stamp_heave, 2, -7), "stamp_smack": (stamp_smack, 3, -3),
    "stamp_wave": (stamp_wave, 2, -8), "stamp_block": (stamp_block, 2, -7),
    "robot_burst": (robot_burst, 3, -4),
    "mote": (mote, 3, -11), "checkpoint": (checkpoint, 1, -9),
    "wharf_water": (wharf_water_loop, 0, -12), "wharf_wind": (wharf_wind_loop, 0, -16),
}


def finish(x, peak_db, loop):
    if not loop:
        x = hp(x, 35)
        # Trim the silent tail, then fade both ends so nothing clicks.
        loud = np.nonzero(np.abs(x) > np.max(np.abs(x)) * 0.003)[0]
        x = x[:loud[-1] + 1].copy()
        head, tail = n_of(0.001), min(n_of(0.012), len(x) // 3)
        x[:head] *= np.linspace(0, 1, head)
        x[-tail:] *= np.linspace(1, 0, tail)
    else:
        x = x - np.mean(x)
    return x * 10 ** (peak_db / 20) / np.max(np.abs(x))


def save(path, x):
    with wave.open(str(path), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(np.round(x * 32767).astype("<i2").tobytes())


def main():
    global rng
    OUT.mkdir(parents=True, exist_ok=True)
    report = "--report" in sys.argv
    for name, (make, takes, peak) in SOUNDS.items():
        rng = np.random.default_rng(zlib.crc32(name.encode()))
        for take in range(max(takes, 1)):
            x = finish(make(), peak, takes == 0)
            label = f"{name}_loop" if takes == 0 else f"{name}_{take + 1}"
            save(OUT / f"{label}.wav", x)
            if report:
                rms = 20 * np.log10(np.sqrt(np.mean(x ** 2)))
                jump = np.max(np.abs(np.diff(x)))
                seam = abs(x[0] - x[-1])
                print(f"{label:<18} {len(x) / RATE:6.3f}s peak {20 * np.log10(np.max(np.abs(x))):6.1f} "
                      f"rms {rms:6.1f} first {x[0]:+.3f} last {x[-1]:+.3f} step {jump:.3f} seam {seam:.3f}")


if __name__ == "__main__":
    main()
