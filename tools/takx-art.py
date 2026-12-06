"""Renders assets/takx.webp, the artwork on the TAKX Audio Codec card.

The picture is a real computation, not a drawing: a short piece of music is
synthesized, and the image shows its spectrogram (top) and the spectrogram of
what is left after linear prediction (bottom), on the same colour scale.
Prediction removes the structure, which is why the lower panel is dim and flat.
It illustrates the idea behind the codec; it is not output from TAKX itself.

    python tools/takx-art.py
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1120, 630
SR = 44100
SECONDS = 12.0
TOP_H, GAP, BOTTOM_H = 418, 6, H - 418 - 6
F_LO, F_HI = 45.0, 20000.0
DB_FLOOR, DB_CEIL = -94.0, -14.0
LPC_ORDER, LPC_BLOCK = 32, 2048

rng = np.random.default_rng(2026)
n = int(SR * SECONDS)
t = np.arange(n) / SR


def note(freq, start, length, harmonics=22, vibrato=0.0, bright=1.0):
    """A plucked harmonic tone with a soft attack and exponential decay."""
    out = np.zeros(n)
    i0, i1 = int(start * SR), min(n, int((start + length) * SR))
    tt = np.arange(i1 - i0) / SR
    env = np.minimum(tt / 0.012, 1.0) * np.exp(-tt * 3.2 / length) * np.minimum((length - tt) / 0.03, 1.0)
    phase = 2 * np.pi * freq * tt + vibrato * np.sin(2 * np.pi * 5.5 * tt)
    for k in range(1, harmonics + 1):
        if freq * k > 15000:
            break
        out[i0:i1] += np.sin(k * phase) * env / k ** (1.0 / bright)
    return out


def midi(m):
    return 440.0 * 2 ** ((m - 69) / 12)


x = np.zeros(n)
beat = 0.375
chords = [(57, 60, 64, 69), (53, 57, 60, 65), (55, 59, 62, 67), (52, 56, 59, 64)]
for bar in range(8):
    chord = chords[bar % 4]
    for step in range(4):
        start = (bar * 4 + step) * beat
        x += 0.50 * note(midi(chord[step] + 12), start, beat * 1.9, vibrato=0.25, bright=1.3)
        if step % 2 == 0:
            x += 0.42 * note(midi(chord[(step // 2) * 2] + 24), start + beat / 2, beat * 1.2, harmonics=12)
    x += 0.75 * note(midi(chord[0] - 12), bar * 4 * beat, beat * 3.8, harmonics=8, bright=0.8)

# Kick (falling sine) on the beat, hi-hat (high-passed noise) off the beat.
for b in range(int(SECONDS / beat)):
    i0 = int(b * beat * SR)
    if b % 2 == 0:
        tt = np.arange(int(0.22 * SR)) / SR
        seg = np.sin(2 * np.pi * (48 * tt + 95 * (1 - np.exp(-tt * 28)) / 28)) * np.exp(-tt * 16)
        x[i0:i0 + seg.size] += 0.9 * seg[: n - i0]
    else:
        tt = np.arange(int(0.07 * SR)) / SR
        noise = np.diff(rng.standard_normal(tt.size + 1)) * np.exp(-tt * 70)
        x[i0:i0 + noise.size] += 0.16 * noise[: n - i0]

# Two slow sweeps crossing each other, and a quiet noise floor.
up = np.sin(2 * np.pi * np.cumsum(180.0 * (9000.0 / 180.0) ** (t / SECONDS)) / SR)
down = np.sin(2 * np.pi * np.cumsum(12000.0 * (300.0 / 12000.0) ** (t / SECONDS)) / SR)
x += 0.10 * up + 0.07 * down + 0.0015 * rng.standard_normal(n)
x /= np.abs(x).max() * 1.05


def lpc_residual(sig):
    """Block-wise linear prediction (autocorrelation method); returns the prediction error."""
    res = np.zeros_like(sig)
    pad = np.concatenate([np.zeros(LPC_ORDER), sig])
    for b0 in range(0, sig.size, LPC_BLOCK):
        blk = sig[b0:b0 + LPC_BLOCK] * np.hanning(min(LPC_BLOCK, sig.size - b0))
        ac = np.correlate(blk, blk, "full")[blk.size - 1: blk.size + LPC_ORDER]
        ac[0] = ac[0] * (1 + 1e-9) + 1e-12
        R = ac[np.abs(np.subtract.outer(np.arange(LPC_ORDER), np.arange(LPC_ORDER)))]
        a = np.linalg.solve(R, ac[1:LPC_ORDER + 1])
        seg = pad[b0: b0 + LPC_BLOCK + LPC_ORDER]
        pred = np.convolve(seg, np.concatenate([[0.0], a]))[LPC_ORDER: seg.size]
        res[b0:b0 + pred.size] = sig[b0:b0 + pred.size] - pred
    return res


def spectrogram(sig, height):
    """Log-frequency magnitude spectrogram in dB, W columns by `height` rows (low frequencies at the bottom)."""
    win = 4096
    hop = (sig.size - win) / (W - 1)
    window = np.hanning(win)
    cols = np.empty((W, win // 2 + 1))
    for c in range(W):
        i0 = int(round(c * hop))
        cols[c] = np.abs(np.fft.rfft(sig[i0:i0 + win] * window)) / (window.sum() / 2)
    freqs = np.geomspace(F_HI, F_LO, height)
    bins = freqs * win / SR
    lo = np.floor(bins).astype(int)
    frac = bins - lo
    mag = cols[:, lo] * (1 - frac) + cols[:, np.minimum(lo + 1, win // 2)] * frac
    return 20 * np.log10(np.maximum(mag.T, 1e-9))


STOPS = [(0.00, (13, 21, 28)), (0.30, (16, 47, 58)), (0.55, (26, 122, 118)),
         (0.78, (131, 223, 202)), (1.00, (250, 244, 205))]


def colourize(db):
    v = np.clip((db - DB_FLOOR) / (DB_CEIL - DB_FLOOR), 0, 1) ** 1.15
    pos = np.array([s[0] for s in STOPS])
    rgb = np.stack([np.interp(v, pos, [s[1][ch] for s in STOPS]) for ch in range(3)], axis=-1)
    return rgb.astype(np.uint8)


residual = lpc_residual(x)
canvas = np.full((H, W, 3), STOPS[0][1], dtype=np.uint8)
canvas[:TOP_H] = colourize(spectrogram(x, TOP_H))
canvas[TOP_H + GAP:] = colourize(spectrogram(residual, BOTTOM_H))
img = Image.fromarray(canvas)
draw = ImageDraw.Draw(img, "RGBA")

try:
    font = ImageFont.truetype("consola.ttf", 15)
    small = ImageFont.truetype("consola.ttf", 12)
except OSError:
    font = small = ImageFont.load_default()


def label(xy, text, f=font):
    box = draw.textbbox(xy, text, font=f)
    draw.rectangle((box[0] - 7, box[1] - 5, box[2] + 7, box[3] + 5), fill=(13, 21, 28, 205))
    draw.text(xy, text, font=f, fill=(237, 243, 245, 255))


def ticks(top, height):
    for hz, name in ((100, "100 Hz"), (1000, "1 kHz"), (10000, "10 kHz")):
        y = top + (np.log(F_HI / hz) / np.log(F_HI / F_LO)) * (height - 1)
        draw.line((W - 14, y, W, y), fill=(237, 243, 245, 150), width=1)
        tw = draw.textlength(name, font=small)
        draw.text((W - 20 - tw, y - 7), name, font=small, fill=(237, 243, 245, 170))


ticks(0, TOP_H)
ticks(TOP_H + GAP, BOTTOM_H)
label((22, 20), "INPUT PCM  /  44.1 kHz SPECTROGRAM")
label((22, TOP_H + GAP + 16), f"AFTER LINEAR PREDICTION  /  ORDER-{LPC_ORDER} RESIDUAL, SAME SCALE")

out = Path(__file__).resolve().parent.parent / "assets" / "takx.webp"
img.save(out, "WEBP", quality=80, method=6)
gain = 10 * np.log10(np.mean(x ** 2) / np.mean(residual ** 2))
print(f"wrote {out} ({out.stat().st_size} bytes); prediction gain {gain:.1f} dB")
