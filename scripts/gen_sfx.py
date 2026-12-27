import json
import os
import wave
import numpy as np
from scipy.signal import butter, filtfilt

SYNC_JSON = "src/data/sync.json"
OUT_WAV = "public/audio/sfx_bed.wav"
SR = 44100

def lowpass(sig, cutoff, order=3):
    b, a = butter(order, min(0.99, cutoff / (SR * 0.5)), btype="low")
    return filtfilt(b, a, sig)

def bandpass(sig, lo, hi, order=2):
    b, a = butter(order, [max(0.001, lo / (SR * 0.5)), min(0.99, hi / (SR * 0.5))], btype="band")
    return filtfilt(b, a, sig)

def add_at(buf_l, buf_r, start_sec, sig_l, sig_r=None):
    if sig_r is None:
        sig_r = sig_l
    idx = int(max(0, start_sec) * SR)
    end = min(len(buf_l), idx + len(sig_l))
    if end > idx:
        buf_l[idx:end] += sig_l[:end - idx]
        buf_r[idx:end] += sig_r[:end - idx]

def make_boom(dur=1.4, f_hi=110.0, f_lo=28.0, amp=0.38):
    n = int(dur * SR)
    it = np.arange(n) / SR
    freq = f_lo + (f_hi - f_lo) * np.exp(-it * 8.5)
    phase = 2 * np.pi * np.cumsum(freq) / SR
    return np.sin(phase) * np.exp(-it * 2.5) * amp

def make_whoosh(rng, dur=0.45, lo=260, hi=2400, amp=0.14):
    n = int(dur * SR)
    st = np.arange(n) / SR
    noise = bandpass(rng.standard_normal(n), lo, hi)
    return noise * (np.sin(np.pi * st / dur) ** 1.5) * amp

def make_ui_chime():
    n = int(0.32 * SR)
    ut = np.arange(n) / SR
    return (
        np.sin(2 * np.pi * 880 * ut) * 0.55
        + np.sin(2 * np.pi * 1320 * ut) * 0.35
        + np.sin(2 * np.pi * 1760 * ut) * 0.15
    ) * np.exp(-ut * 11.5) * 0.085

def make_metallic_clang(dur=1.1, amp=0.22):
    n = int(dur * SR)
    it = np.arange(n) / SR
    return (
        np.sin(2 * np.pi * 580 * it) * 0.42
        + np.sin(2 * np.pi * 1140 * it) * 0.32
        + np.sin(2 * np.pi * 2380 * it) * 0.18
        + np.sin(2 * np.pi * 3420 * it) * 0.12
    ) * np.exp(-it * 7.8) * amp

def make_vibranium_ring(dur=1.3, amp=0.24):
    n = int(dur * SR)
    it = np.arange(n) / SR
    return (
        np.sin(2 * np.pi * 490 * it) * 0.38
        + np.sin(2 * np.pi * 980 * it) * 0.36
        + np.sin(2 * np.pi * 1960 * it) * 0.24
        + np.sin(2 * np.pi * 2940 * it) * 0.14
    ) * np.exp(-it * 4.2) * amp

def generate(sync_path=SYNC_JSON, out_path=OUT_WAV):
    with open(sync_path, "r", encoding="utf-8") as f:
        sync = json.load(f)

    dur = float(sync["durationSeconds"])
    s = sync["shots"]
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR
    rng = np.random.default_rng(2027)

    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    fade_in = np.minimum(1.0, t / 0.45)
    fade_out = np.minimum(1.0, np.maximum(0.0, (dur - t) / 0.55))

    m1 = np.clip((s["s07_min2_lightning"] - t) / 0.5, 0, 1)
    m2 = np.clip((t - s["s07_min2_lightning"]) / 0.4, 0, 1) * np.clip((s["s11_min3_thor_smile"] - t) / 0.4, 0, 1)
    m3 = np.clip((t - s["s11_min3_thor_smile"]) / 0.4, 0, 1) * np.clip((s["s13_min4_sword"] - t) / 0.4, 0, 1)
    m4 = np.clip((t - s["s13_min4_sword"]) / 0.4, 0, 1) * np.clip((s["s15_peter_steve_look"] - t) / 0.25, 0, 1)

    pulse = 0.55 + 0.45 * np.sin(2 * np.pi * 2.2 * t)
    pad1 = (0.5 * np.sin(2 * np.pi * 73.42 * t) + 0.3 * np.sin(2 * np.pi * 110.0 * t) + 0.18 * np.sin(2 * np.pi * 138.59 * t)) * m1 * 0.11
    pad2 = (0.5 * np.sin(2 * np.pi * 73.42 * t) + 0.32 * np.sin(2 * np.pi * 146.83 * t) + 0.25 * np.sin(2 * np.pi * 220.0 * t)) * (0.65 + 0.35 * pulse) * m2 * 0.13
    pad3 = (0.45 * np.sin(2 * np.pi * 146.83 * t) + 0.32 * np.sin(2 * np.pi * 185.0 * t) + 0.24 * np.sin(2 * np.pi * 220.0 * t) + 0.14 * np.sin(2 * np.pi * 293.66 * t)) * m3 * 0.115
    pad4 = (0.58 * np.sin(2 * np.pi * 55.0 * t) + 0.34 * np.sin(2 * np.pi * 110.0 * t) + 0.22 * np.sin(2 * np.pi * 164.81 * t)) * (0.6 + 0.4 * pulse) * m4 * 0.13

    bed = lowpass((pad1 + pad2 + pad3 + pad4) * fade_in * fade_out, 580)
    left += bed
    right += np.roll(bed, 190)

    wind = bandpass(rng.standard_normal(n), 200, 950) * 0.014 * fade_in * fade_out
    left += wind
    right += np.roll(wind, 280)

    chime = make_ui_chime()
    for k in ["s02_min1_charge", "s07_min2_lightning", "s11_min3_thor_smile", "s13_min4_sword"]:
        add_at(left, right, s[k] + 0.04, chime)

    add_at(left, right, 0.25, make_boom(0.9, 86.0, 32.0, 0.20))

    add_at(left, right, s["s04_peter_swing"] + 0.12, make_whoosh(rng, 0.42, 600, 3600, 0.16))
    vib_n = int(1.4 * SR)
    vt = np.arange(vib_n) / SR
    vib = (np.sin(2 * np.pi * (62 + 12 * np.sin(2 * np.pi * 18 * vt)) * vt) * np.exp(-vt * 0.8)) * 0.16
    add_at(left, right, s["s04_peter_swing"] + 1.2, vib)

    add_at(left, right, s["s05_peter_lift"] + 0.25, make_boom(1.3, 120.0, 30.0, 0.34))
    add_at(left, right, s["s05_peter_lift"] + 0.25, make_metallic_clang(0.9, 0.14))

    add_at(left, right, s["s06_everyone_freeze"] + 0.05, make_whoosh(rng, 0.25, 180, 900, 0.14))

    cr_n = int(2.8 * SR)
    spikes = (rng.random(cr_n) > 0.9955).astype(np.float64) * rng.uniform(0.6, 1.4, cr_n)
    crackle = bandpass(rng.standard_normal(cr_n) * 0.12 + spikes * 1.8, 1700, 7200) * 0.085
    add_at(left, right, s["s07_min2_lightning"] + 0.2, crackle, np.roll(crackle, 90))
    add_at(left, right, s["s07_min2_lightning"] + 0.35, make_boom(1.3, 98.0, 32.0, 0.28))

    thwip = make_whoosh(rng, 0.28, 900, 4800, 0.22)
    zap_n = int(0.65 * SR)
    zt = np.arange(zap_n) / SR
    zap = bandpass(rng.standard_normal(zap_n), 1800, 6200) * np.exp(-zt * 5.0) * 0.14
    add_at(left, right, s["s08_web_combo"] + 0.6, thwip)
    add_at(left, right, s["s08_web_combo"] + 0.62, zap, np.roll(zap, 45))

    clash_t = s["s09_thanos_charge"] + 0.65
    add_at(left, right, clash_t - 0.28, make_whoosh(rng, 0.32, 240, 2200, 0.16))
    add_at(left, right, clash_t, make_boom(1.4, 125.0, 28.0, 0.42))
    clang = make_metallic_clang(1.2, 0.24)
    add_at(left, right, clash_t, clang, np.roll(clang, 30))

    add_at(left, right, s["s10_thanos_pushed"] + 0.12, make_whoosh(rng, 0.85, 220, 1200, 0.15))

    strike_t = s["s12_lightning_strike"] + 0.52
    thunder = bandpass(rng.standard_normal(int(1.8 * SR)), 80, 2500) * np.exp(-np.arange(int(1.8 * SR)) / SR * 3.1) * 0.30
    s_boom = make_boom(1.7, 130.0, 26.0, 0.44)
    s_th = thunder[:len(s_boom)]
    add_at(left, right, strike_t, s_boom + s_th, s_boom + np.roll(s_th, 120))

    add_at(left, right, s["s13_min4_sword"] + 1.0, make_whoosh(rng, 0.55, 180, 1600, 0.16))

    catch_t = s["s14_cap_catch"] + 0.55
    add_at(left, right, catch_t, make_boom(1.3, 108.0, 32.0, 0.36))
    vring = make_vibranium_ring(1.4, 0.24)
    add_at(left, right, catch_t, vring, np.roll(vring, 40))

    spark_pop = bandpass(rng.standard_normal(int(0.12 * SR)), 2200, 5600) * np.exp(-np.arange(int(0.12 * SR)) / SR * 28.0) * 0.08
    add_at(left, right, s["s15_peter_steve_look"] + 0.35, spark_pop)
    pluck_n = int(0.45 * SR)
    pt = np.arange(pluck_n) / SR
    pluck = (np.sin(2 * np.pi * 293.66 * pt) * 0.55 + np.sin(2 * np.pi * 440.0 * pt) * 0.25) * np.exp(-pt * 7.5) * 0.11
    add_at(left, right, s["s16_thor_punchline"] + 2.85, pluck)

    stereo = np.stack([left, right], axis=1)
    peak = np.max(np.abs(stereo))
    if peak > 0.74:
        stereo = stereo * (0.74 / peak)
    pcm = (np.tanh(stereo * 1.1) * 32767 * 0.80).astype(np.int16)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with wave.open(out_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    print(f"Generated {out_path}: {dur:.2f}s stereo 44.1kHz ({os.path.getsize(out_path):,} bytes)")

if __name__ == "__main__":
    generate()
