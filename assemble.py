"""Checks every frame, builds synchronized Foley SFX, mixes with voiceover, and writes final MP4."""
import os, sys, wave, subprocess, numpy as np
from PIL import Image

FRAMES = sys.argv[1] if len(sys.argv) > 1 else "frames"
OUT = sys.argv[2] if len(sys.argv) > 2 else "marching_bridge_hybrid.mp4"
TOTAL, FPS, SR = 601, 30, 48000
HERE = os.path.dirname(os.path.abspath(__file__))

bad = []
size = None
for f in range(TOTAL):
    p = os.path.join(FRAMES, "f%04d.png" % f)
    try:
        im = Image.open(p)
        im.load()
        size = size or im.size
        if im.size != size or np.asarray(im.resize((54, 96))).mean() < 12:
            bad.append(f)
    except Exception:
        bad.append(f)
if bad:
    sys.exit("Missing, broken or black frames (%d): %s" % (len(bad), bad[:40]))
print("All", TOTAL, "frames OK at", size)

try:
    tw, th = 270, 480
    sheet = Image.new("RGB", (tw * 3 + 32, th * 3 + 32), (18, 22, 28))
    sample_frames = [30, 95, 155, 205, 260, 330, 405, 490, 588]
    for idx, sf in enumerate(sample_frames):
        im = Image.open(os.path.join(FRAMES, "f%04d.png" % sf)).resize((tw, th), Image.Resampling.LANCZOS)
        r_i, c_i = divmod(idx, 3)
        sheet.paste(im, (8 + c_i * (tw + 8), 8 + r_i * (th + 8)))
    sheet.save("contact_sheet.png", quality=92)
    print("Wrote contact_sheet.png")
except Exception as exc:
    print("Contact sheet skipped:", exc)

rng = np.random.default_rng(5)
sfx = np.zeros(int(SR * TOTAL / FPS) + SR, np.float32)


def add(t, sound, gain):
    i = int(t * SR)
    if i < len(sfx):
        sfx[i:i + len(sound)] += sound[:len(sfx) - i] * gain


def noise(dur, smooth):
    n = rng.standard_normal(int(SR * dur)).astype(np.float32)
    return np.convolve(n, np.ones(smooth) / smooth, "same") * (smooth ** 0.5)


def env(n, decay):
    t = np.arange(n) / SR
    return (np.exp(-t * decay) * np.minimum(t / 0.004, 1)).astype(np.float32)


def thud():
    n = int(SR * 0.24)
    t = np.arange(n) / SR
    return (
        np.sin(2 * np.pi * (95 - 115 * t) * t) * env(n, 20)
        + noise(0.24, 38) * env(n, 38) * 0.55
    ).astype(np.float32)


def creak(dur=0.42):
    n = int(SR * dur)
    t = np.arange(n) / SR
    f = 420.0 + 110.0 * np.sin(2 * np.pi * 3.0 * t)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.6 + np.sin(2 * np.pi * np.cumsum(f * 1.48) / SR) * 0.35
    return (s * np.sin(np.linspace(0, np.pi, n)) ** 1.4).astype(np.float32)


def clank_snap():
    n = int(SR * 0.95)
    t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) / (i + 1) for i, f in enumerate((640, 1390, 2240, 3520)))
    boom = np.sin(2 * np.pi * 68 * t) * env(n, 14) * 0.75
    return (s * env(n, 6) + noise(0.95, 3) * env(n, 30) * 1.2 + boom).astype(np.float32)


def whoosh(d=0.42, chime=False):
    n = int(SR * d)
    t = np.arange(n) / SR
    s = noise(d, 24) * (np.sin(np.linspace(0, np.pi, n)) ** 2)
    if chime:
        s = s + np.sin(2 * np.pi * 880 * t) * env(n, 10) * 0.25
    return s.astype(np.float32)


def fall_whistle(d=0.72):
    n = int(SR * d)
    t = np.arange(n) / SR
    freq = 860.0 * np.exp(-t * 1.55)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    e = np.minimum(1.0, t / 0.04) * np.minimum(1.0, (d - t) / 0.05)
    return (np.sin(phase) * e).astype(np.float32)


def splash():
    n = int(SR * 0.85)
    t = np.arange(n) / SR
    plunge = np.sin(2 * np.pi * (120 * np.exp(-t * 10) + 42) * t) * env(n, 10) * 0.7
    spray = noise(0.85, 6) * env(n, 4.5)
    return (plunge + spray).astype(np.float32)


for k in range(4):
    add(4.24 + k * 0.48, thud(), 0.13)
k = 0
while 11.12 + k * 0.48 < 14.6:
    add(11.12 + k * 0.48, thud(), 0.11 + 0.022 * k)
    k += 1
for t in (2.50, 7.60, 14.55, 18.60):
    add(t, whoosh(), 0.07)
for t in (16.08, 16.64, 17.20):
    add(t, whoosh(0.32, chime=True), 0.07)
add(17.44, creak(0.40), 0.10)
add(17.84, clank_snap(), 0.20)
add(18.78, fall_whistle(0.72), 0.09)
add(19.54, splash(), 0.34)

sfx = np.clip(sfx, -1, 1)
with wave.open("sfx.wav", "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((sfx * 32767).astype(np.int16).tobytes())

subprocess.run([
    "ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(FRAMES, "f%04d.png"),
    "-i", os.path.join(HERE, "voice.mp3"), "-i", "sfx.wav",
    "-filter_complex",
    "[1:a]aresample=48000[v];[v][2:a]amix=inputs=2:duration=longest:normalize=0,"
    "loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.8dB,alimiter=limit=0.83:level=false,aresample=48000[a]",
    "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-crf", "17", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-t", "%.4f" % (TOTAL / FPS), "-movflags", "+faststart", OUT,
], check=True)
print("Wrote", OUT)
