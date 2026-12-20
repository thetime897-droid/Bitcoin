"""Sound-Design: Original-Stimme + synthetische SFX + Musikbett, Ducking, -14 LUFS.

Alle Klänge werden per Code erzeugt (lizenzfrei). Ausgabe: build/mix.wav (48 kHz, Stereo)
"""
import os, subprocess, math
import numpy as np
from common import *

SR = 48000
N = int(DUR * SR) + SR // 2
rng = np.random.default_rng(7)


def t_arr(d):
    return np.arange(int(d * SR)) / SR


def env_ad(n, a, d_exp):
    t = np.arange(n) / SR
    e = np.exp(-t / max(d_exp, 1e-4))
    na = max(1, int(a * SR))
    e[:na] *= np.linspace(0, 1, na)
    return e


def onepole_lp(x, fc):
    a = math.exp(-2 * math.pi * fc / SR)
    y = np.empty_like(x)
    s = 0.0
    for i in range(len(x)):
        s = (1 - a) * x[i] + a * s
        y[i] = s
    return y


def lp_fft(x, fc_arr=None, fc=1000.0):
    """Tiefpass via FFT (statisch)."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= 1 / np.sqrt(1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x))


def bp_sweep(noise, f0, f1, q=2.0, seg=1024):
    """Bandpass-Rauschen mit gleitender Mittenfrequenz (blockweise FFT)."""
    out = np.zeros_like(noise)
    n = len(noise)
    win = np.hanning(seg * 2)
    for s in range(0, n, seg):
        blk = noise[s:s + seg * 2]
        if len(blk) < seg * 2:
            blk = np.pad(blk, (0, seg * 2 - len(blk)))
        p = s / max(1, n)
        fc = f0 * (f1 / f0) ** p
        X = np.fft.rfft(blk * win)
        f = np.fft.rfftfreq(len(blk), 1 / SR)
        bw = fc / q
        X *= np.exp(-0.5 * ((f - fc) / bw) ** 2)
        y = np.fft.irfft(X, len(blk))
        e = min(n, s + seg * 2)
        out[s:e] += y[:e - s]
    return out / (np.max(np.abs(out)) + 1e-9)


def reverb(x, dur=0.8, mix_=0.25, seed=1):
    r = np.random.default_rng(seed)
    n = int(dur * SR)
    ir = r.standard_normal(n) * np.exp(-np.arange(n) / SR / (dur / 5))
    ir = lp_fft(ir, fc=5000)
    ir /= np.sqrt(np.sum(ir ** 2))
    wet = np.convolve(x, ir)
    wet = np.pad(wet, (0, len(x) + n - len(wet)))
    out = np.pad(x, (0, n)) * (1 - mix_) + wet * mix_ * 0.6
    return out


def bell(f, d, partials=((1, 1), (2.76, 0.4), (5.4, 0.2), (8.93, 0.08)), decay=0.6):
    t = t_arr(d)
    y = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * (1 + m) / decay) for m, a in partials)
    y *= env_ad(len(t), 0.002, 10)
    return y


def click(d=0.012, fc=3000):
    n = rng.standard_normal(int(d * SR)) * env_ad(int(d * SR), 0.0005, d / 4)
    return bp_sweep(n, fc, fc * 1.2, q=1.5, seg=256) * 0.6


# ---------------------------------------------------------------- SFX
def sx_sub_drop(_):
    t = t_arr(1.0)
    f = 90 * np.exp(-t * 2.2) + 32
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * env_ad(len(t), 0.005, 0.45) * 1.1


def whoosh(d, f0, f1, amp=1.0):
    n = rng.standard_normal(int(d * SR))
    y = bp_sweep(n, f0, f1, q=1.4)
    t = np.linspace(0, 1, len(y))
    e = np.sin(np.pi * t ** 0.7) ** 2
    return y * e * amp


def sx_whoosh_soft(_):
    return whoosh(0.5, 400, 2500, 0.5)


def sx_whoosh_big(_):
    return whoosh(0.45, 250, 5000, 0.85)


def sx_alert_card(_):
    a = bell(880, 0.35, decay=0.25) * 0.5
    b = bell(1320, 0.35, decay=0.25) * 0.5
    y = np.zeros(int(0.5 * SR)); y[:len(a)] += a; s = int(0.09 * SR); y[s:s + len(b)] += b
    return y


def sx_mech_click_seq(_):
    y = np.zeros(int(1.0 * SR))
    for i, tt in enumerate((0.0, 0.12, 0.22, 0.38, 0.5, 0.66)):
        c = click(0.02, 1800 + 400 * i) + 0.4 * np.sin(2 * np.pi * 140 * t_arr(0.02)) * env_ad(int(0.02 * SR), 0.001, 0.01)
        s = int(tt * SR); y[s:s + len(c)] += c * 0.7
    return y


def sx_riser_short(_):
    t = t_arr(0.55)
    f = 300 * (6 ** (t / 0.55))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.25
    n = bp_sweep(rng.standard_normal(len(t)), 500, 6000, q=1.2) * 0.5
    return (tone + n) * (t / 0.55) ** 2


def sx_impact_soft(_):
    t = t_arr(0.6)
    y = np.sin(2 * np.pi * (55 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 7)
    y += lp_fft(rng.standard_normal(len(t)), fc=1800) * np.exp(-t * 25) * 0.5
    return y * 0.9


def sx_impact_big(_):
    t = t_arr(1.2)
    y = np.sin(2 * np.pi * (45 + 60 * np.exp(-t * 25)) * t) * np.exp(-t * 4)
    y += lp_fft(rng.standard_normal(len(t)), fc=2500) * np.exp(-t * 12) * 0.6
    return reverb(y, 1.0, 0.3)[:int(1.6 * SR)] * 1.0


def sx_card_pop(_):
    t = t_arr(0.12)
    f = 520 + 700 * (t / 0.12)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(t), 0.002, 0.04)
    return y * 0.45 + np.pad(click(0.01, 4000), (0, len(t) - int(0.01 * SR))) * 0.3


def sx_ticker_run(d):
    y = np.zeros(int((d + 0.1) * SR))
    tt = 0.0; k = 0
    while tt < d:
        c = click(0.008, 5000) * 0.5
        s = int(tt * SR); y[s:s + len(c)] += c
        tt += 0.03 + 0.07 * (tt / d) ** 2
        k += 1
    return y


def sx_lock_ding(_):
    return reverb(bell(1568, 1.0, decay=0.5), 0.6, 0.2) * 0.55


def sx_rise_swell(d):
    t = t_arr(d)
    y = np.zeros(len(t))
    for f in (220, 277.2, 329.6, 440):
        y += np.sin(2 * np.pi * f * (1 + 0.06 * t / d) * t) * 0.2
    y += bp_sweep(rng.standard_normal(len(t)), 300, 4000, q=1.0) * 0.25
    return y * (t / d) ** 1.5 * np.minimum(1, (d - t) * 8)


def sx_cash_ding(_):
    a = bell(2093, 0.8, decay=0.35) * 0.4
    b = bell(2637, 0.8, decay=0.35) * 0.4
    y = np.zeros(int(1.0 * SR)); y[:len(a)] += a; s = int(0.07 * SR); y[s:s + len(b)] += b
    return reverb(y, 0.5, 0.2)


def sx_vote_clicks(_):
    y = np.zeros(int(2.2 * SR))
    for k in range(12):
        tt = 0.05 + k * 0.13
        c = bell(1000 + 60 * k, 0.12, decay=0.05) * 0.35
        ck = click(0.006, 3500) * 0.3
        c[:len(ck)] += ck
        s = int(tt * SR); y[s:s + len(c)] += c
    return y


def sx_success_chime(_):
    y = np.zeros(int(1.6 * SR))
    for i, f in enumerate((1046.5, 1318.5, 1568, 2093)):
        b = bell(f, 1.0, decay=0.45) * 0.35
        s = int(i * 0.07 * SR); y[s:s + len(b)] += b
    return reverb(y, 0.8, 0.25)


def sx_draw_tick(d):
    y = np.zeros(int((d + 0.1) * SR))
    tt = 0.0
    while tt < d:
        c = click(0.006, 2500) * 0.25
        s = int(tt * SR); y[s:s + len(c)] += c
        tt += 0.075
    return y


def sx_pitch_fall(_):
    t = t_arr(0.7)
    f = 880 * (0.22 ** (t / 0.7))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env_ad(len(t), 0.01, 0.4)
    y += np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * env_ad(len(t), 0.01, 0.3) * 0.3
    return y * 0.45


def sx_warn_ping(_):
    y = np.zeros(int(0.9 * SR))
    for i, f in enumerate((932, 698, 932, 698)):
        b = bell(f, 0.2, partials=((1, 1), (2, 0.3)), decay=0.12) * 0.4
        s = int(i * 0.16 * SR); y[s:s + len(b)] += b
    return y


def sx_low_pulse(d):
    y = np.zeros(int((d + 0.4) * SR))
    for tt in np.arange(0, d, 0.42):
        for o in (0, 0.14):
            t = t_arr(0.25)
            b = np.sin(2 * np.pi * 52 * t) * np.exp(-t * 18) * (0.8 if o == 0 else 0.55)
            s = int((tt + o) * SR); y[s:s + len(b)] += b
    return y


def sx_paper_rip(_):
    n = int(0.4 * SR)
    y = np.zeros(n)
    for k in range(60):
        s = int(rng.uniform(0, 0.33) * SR)
        g = rng.standard_normal(int(0.012 * SR)) * env_ad(int(0.012 * SR), 0.0005, 0.004)
        y[s:s + len(g)] += g * rng.uniform(0.3, 1)
    y = bp_sweep(y, 1500, 4500, q=0.8)
    return y * env_ad(n, 0.01, 0.2) * 0.6


def sx_gong(_):
    t = t_arr(2.2)
    y = sum(a * np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * np.exp(-t / dd)
            for f, a, dd in ((110, 1, 1.2), (164, 0.6, 0.9), (231, 0.45, 0.7), (298, 0.3, 0.5), (412, 0.2, 0.35)))
    y *= env_ad(len(t), 0.004, 50)
    return reverb(y * 0.5, 1.2, 0.3)


def sx_silence_gap(_):
    return np.zeros(10)


SFX = {k[3:]: v for k, v in globals().items() if k.startswith("sx_")}


# ---------------------------------------------------------------- Musik
def music():
    bpm = CFG["audio"]["music_bpm"]
    beat = 60 / bpm
    out = np.zeros((N, 2))
    A, Bb = 220.0, 1.0
    note = lambda st: 220.0 * 2 ** (st / 12)
    # Akkorde (Halbtöne relativ zu A3) je Takt (4 Schläge)
    drive = [[-9, -5, -2, 3], [-4, 0, 3, 7], [0, 3, 7, 12], [-2, 2, 5, 10]]   # C, F, Am, G (relativ A)
    dark = [[0, 3, 7, 12], [-7, -2, 1, 5], [-5, -1, 2, 7], [0, 3, 7, 12]]       # Am, Dm, E, Am
    resolve = [[-4, 0, 3, 7], [-2, 2, 5, 10], [-9, -5, -2, 3]]               # F, G, C
    bar = 4 * beat

    def chords_at(t):
        if t < 13.8:
            return drive[int(t // bar) % 4]
        if t < 17.5:
            return dark[int((t - 13.8) // bar) % 4]
        return resolve[min(2, int((t - 17.5) // (bar / 2)))]

    # Pad (verstimmte Sägezähne, weich gefiltert)
    step = int(0.05 * SR)
    pad = np.zeros(N)
    ph = {}
    for s0 in range(0, N, step):
        t0 = s0 / SR
        ch = chords_at(t0)
        tt = np.arange(s0, min(N, s0 + step)) / SR
        for i, st in enumerate(ch):
            f = note(st)
            for det in (-0.12, 0.12):
                ff = f * 2 ** (det / 12)
                key = (i, det)
                p0 = ph.get(key, 0.0)
                phase = p0 + 2 * np.pi * ff * (tt - t0)
                pad[s0:s0 + len(tt)] += ((phase / np.pi) % 2 - 1) * 0.05
                ph[key] = p0 + 2 * np.pi * ff * len(tt) / SR
    pad = lp_fft(pad, fc=1400)
    # Sub-Bass auf Grundton
    bass = np.zeros(N)
    t = np.arange(N) / SR
    root = np.array([note(chords_at(x)[0] - 12) for x in t[::step]])
    rootf = np.repeat(root, step)[:N]
    bass = np.sin(2 * np.pi * np.cumsum(rootf) / SR) * 0.22
    pump = 1 - 0.55 * np.exp(-((t % beat) / 0.09))
    # Kick, Hats, Pluck-Arpeggio
    drums = np.zeros(N)
    for b in np.arange(1.6, DUR, beat):
        if 13.8 <= b < 14.6:
            continue
        kt = t_arr(0.3)
        k = np.sin(2 * np.pi * (48 + 90 * np.exp(-kt * 35)) * kt) * np.exp(-kt * 10)
        s = int(b * SR); drums[s:s + len(k)] += k[:max(0, min(len(k), N - s))] * 0.55
        h = rng.standard_normal(int(0.04 * SR)) * env_ad(int(0.04 * SR), 0.001, 0.012)
        h = h - np.convolve(h, np.ones(6) / 6, mode="same")
        s2 = int((b + beat / 2) * SR); drums[s2:s2 + len(h)] += h[:max(0, min(len(h), N - s2))] * 0.18
    arp = np.zeros(N)
    for i, b in enumerate(np.arange(1.6, DUR, beat / 2)):
        ch = chords_at(b)
        f = note(ch[i % 4] + 12)
        pt = t_arr(0.25)
        p = np.sin(2 * np.pi * f * pt) * np.exp(-pt * 14) * 0.08
        s = int(b * SR); arp[s:s + len(p)] += p[:max(0, min(len(p), N - s))]
    # Intro: nur Pad + gefilterter Aufbau
    intro = np.clip((t - 0.0) / 1.6, 0, 1)
    mus_l = pad * (0.5 + 0.5 * intro) + bass * pump * (t > 1.6) + drums + arp * 0.9
    mus_r = pad * (0.5 + 0.5 * intro) + bass * pump * (t > 1.6) + drums + np.roll(arp, int(0.012 * SR)) * 0.9
    m = np.stack([mus_l, mus_r], 1)
    # Stille-Loch vor dem Ausbruch + Ausblenden der Wende
    gap = np.ones(N)
    gap[int(12.55 * SR):int(12.72 * SR)] = 0.0
    m *= gap[:, None]
    return m / (np.max(np.abs(m)) + 1e-9)


def load_voice():
    raw = os.path.join(BUILD, "voice_proc.f32")
    chain = ("highpass=f=70,equalizer=f=250:t=q:w=1.0:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=2,"
             "acompressor=threshold=-20dB:ratio=2.5:attack=5:release=100:makeup=2")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(ROOT, CFG["audio"]["voice"]), "-af", chain,
                    "-ar", str(SR), "-ac", "1", "-f", "f32le", raw], check=True)
    v = np.fromfile(raw, dtype=np.float32).astype(np.float64)
    os.remove(raw)
    v = np.pad(v, (0, max(0, N - len(v))))[:N]
    return v / (np.max(np.abs(v)) + 1e-9) * 0.9


def db(x):
    return 10 ** (x / 20)


def main():
    voice = load_voice()
    # Ducking-Hüllkurve aus der Stimme
    env = np.sqrt(np.convolve(voice ** 2, np.ones(2400) / 2400, mode="same"))
    act = np.clip(env / 0.05, 0, 1)
    act = np.convolve(act, np.ones(9600) / 9600, mode="same")
    duck = 1 - (1 - db(-CFG["audio"].get("duck_db", 9))) * act
    mus = music() * db(CFG["audio"]["music_gain_db"] + 6) * duck[:, None]
    # Ende: Musik in den Loop führen (kein Ausblenden auf Stille)
    sfx = np.zeros((N, 2))
    for c in CFG["sfx"]:
        fn = SFX[c["cue"]]
        y = fn(c.get("dur", 1.0))
        s = int(c["t"] * SR)
        e = min(N, s + len(y))
        pan = {"whoosh_big": 0.0, "whoosh_soft": -0.3}.get(c["cue"], 0.0)
        if c["cue"].startswith("whoosh"):
            # Stereo-Bewegung links -> rechts
            p = np.linspace(-0.8, 0.8, e - s)
            l = np.sqrt((1 - p) / 2); r = np.sqrt((1 + p) / 2)
            sfx[s:e, 0] += y[:e - s] * l; sfx[s:e, 1] += y[:e - s] * r
        else:
            sfx[s:e, 0] += y[:e - s] * math.sqrt((1 - pan) / 2) * 1.414
            sfx[s:e, 1] += y[:e - s] * math.sqrt((1 + pan) / 2) * 1.414
    sfx *= db(CFG["audio"]["sfx_gain_db"])
    v2 = np.stack([voice, voice], 1)
    mixd = v2 + mus + sfx
    mixd = mixd[:int(DUR * SR)]
    tmp = os.path.join(BUILD, "mix_pre.wav")
    import wave
    with wave.open(tmp, "wb") as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((np.clip(mixd / (np.max(np.abs(mixd)) + 1e-9) * 0.8, -1, 1) * 32767).astype(np.int16).tobytes())
    a = CFG["audio"]
    ln = f"loudnorm=I={a['target_lufs']}:TP={a['true_peak']}:LRA=9"
    # Zwei Durchgänge für exakte Lautheit
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af", ln + ":print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    import json, re
    js = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr).group(0))
    ln2 = (ln + f":measured_I={js['input_i']}:measured_TP={js['input_tp']}:measured_LRA={js['input_lra']}"
           f":measured_thresh={js['input_thresh']}:offset={js['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", ln2 + ",aresample=48000", "-ar", "48000",
                    os.path.join(BUILD, "mix.wav")], check=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", os.path.join(BUILD, "mix.wav"), "-af", "ebur128=peak=true",
                        "-f", "null", "-"], capture_output=True, text=True)
    print("\n".join(l for l in r.stderr.splitlines()[-12:] if any(k in l for k in ("I:", "Peak:", "LRA:"))))


if __name__ == "__main__":
    main()
