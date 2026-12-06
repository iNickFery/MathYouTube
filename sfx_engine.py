"""
sfx_engine.py — موتور DSP رویه‌ای استودیویی (Pure NumPy + wave — صفر وابستگی خارجی)
کیفیت 48kHz Stereo 16-bit PCM با طراحی صدای مینیمال و مسترینگ کالیبره‌شده برای زیر صدای نریشن:
- ریورب استودیویی واقعی (FFT Diffused Stereo Convolution Reverb با میرایی فرکانس بالا)
- ووش سینمایی با فیلتر میان‌گذر متحرک در زمان (STFT Dynamic Bandpass Sweep)
- پیانوی آکوستیک نمدی (Felt Grand Piano) با مدل فیزیکی سیم سخت، نقطه ضربه ۱/۷ چکش و میرایی دومرحله‌ای
- تیک‌های کاملاً خشک و چوبی/لمسی (بدون اکوی حمام و بدون افکت حباب آب)
- کلیک‌های تیز و واقعی شمارشگر گایگر (خشک، بدون اکو و با جای‌گذاری استریوی سمت چپ)
- آکوردهای آنالوگ گرم با باز و بسته شدن تدریجی فیلتر
"""
import math
import os
import wave
import numpy as np

SAMPLE_RATE = 48000
SFX_DIR = "_sfx_cache"
_IR_CACHE: dict[tuple[float, float], tuple[np.ndarray, np.ndarray]] = {}


def _normalize_stereo(stereo: np.ndarray, target_peak: float) -> np.ndarray:
    """مسترینگ دقیق سطح پیک استریو پس از تمام مراحل DSP و ریورب."""
    peak = float(np.max(np.abs(stereo))) + 1e-8
    return (stereo / peak) * target_peak


def _write_stereo_wav(path: str, stereo: np.ndarray) -> str:
    """ذخیره آرایه استریو (N, 2) به WAV استاندارد 48kHz 16-bit با حفاظت ضدکلیک."""
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    clipped = np.tanh(stereo * 1.05) / np.tanh(1.05)
    clipped = np.clip(clipped, -0.98, 0.98).astype(np.float32)

    fade_in = min(int(0.002 * SAMPLE_RATE), len(clipped) // 4)
    fade_out = min(int(0.006 * SAMPLE_RATE), len(clipped) // 4)
    if fade_in > 1:
        clipped[:fade_in] *= np.linspace(0.0, 1.0, fade_in, dtype=np.float32)[:, None]
    if fade_out > 1:
        clipped[-fade_out:] *= np.linspace(1.0, 0.0, fade_out, dtype=np.float32)[:, None]

    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(pcm.tobytes())
    return path


def _fft_lowpass(sig: np.ndarray, cutoff_hz: float, order: int = 4) -> np.ndarray:
    n = len(sig)
    spec = np.fft.rfft(sig)
    freqs = np.fft.rfftfreq(n, d=1.0 / SAMPLE_RATE)
    resp = 1.0 / np.sqrt(1.0 + (freqs / max(cutoff_hz, 20.0)) ** (2 * order))
    return np.fft.irfft(spec * resp, n=n).astype(np.float32)


def _fft_bandpass(sig: np.ndarray, low_hz: float, high_hz: float, order: int = 3) -> np.ndarray:
    n = len(sig)
    spec = np.fft.rfft(sig)
    freqs = np.fft.rfftfreq(n, d=1.0 / SAMPLE_RATE)
    safe_f = np.maximum(freqs, 1.0)
    hp = 1.0 / np.sqrt(1.0 + (low_hz / safe_f) ** (2 * order))
    lp = 1.0 / np.sqrt(1.0 + (freqs / max(high_hz, low_hz + 10.0)) ** (2 * order))
    resp = np.where(freqs > 15.0, hp * lp, 0.0)
    return np.fft.irfft(spec * resp, n=n).astype(np.float32)


def _get_hall_ir(rt60: float = 1.35, damp_hz: float = 3400.0) -> tuple[np.ndarray, np.ndarray]:
    """پاسخ ضربه استریوی دیفیوزشده واقعی برای ریورب سالن گرم با جذب فرکانس‌های بالا."""
    key = (round(rt60, 2), round(damp_hz, 0))
    if key in _IR_CACHE:
        return _IR_CACHE[key]

    ir_len = int(rt60 * 0.92 * SAMPLE_RATE)
    t = np.linspace(0.0, ir_len / SAMPLE_RATE, ir_len, endpoint=False, dtype=np.float32)
    pre_delay = int(0.014 * SAMPLE_RATE)

    tau_low = rt60 / 6.91
    tau_high = (rt60 * 0.42) / 6.91
    env_low = np.exp(-t / tau_low) * np.clip(t / 0.025, 0.0, 1.0)
    env_high = np.exp(-t / tau_high) * np.clip(t / 0.018, 0.0, 1.0)

    irs = []
    for seed in (701, 709):
        rng = np.random.default_rng(seed)
        noise = rng.standard_normal(ir_len).astype(np.float32)
        low_part = _fft_lowpass(noise, cutoff_hz=damp_hz * 0.45, order=2) * env_low
        high_part = _fft_bandpass(noise, low_hz=damp_hz * 0.45, high_hz=damp_hz * 2.2, order=2) * env_high
        ir = low_part + 0.55 * high_part
        ir = np.concatenate([np.zeros(pre_delay, dtype=np.float32), ir[:-pre_delay]])
        energy = float(np.sqrt(np.sum(ir * ir)) + 1e-8)
        irs.append((ir / energy).astype(np.float32))

    _IR_CACHE[key] = (irs[0], irs[1])
    return _IR_CACHE[key]


def _convolve_hall_reverb(mono: np.ndarray, wet: float = 0.24, rt60: float = 1.35, damp_hz: float = 3400.0) -> np.ndarray:
    """کانولوشن سریع FFT با پاسخ ضربه استریوی سالن واقعی (بدون هیچ اکوی گسسته)."""
    ir_l, ir_r = _get_hall_ir(rt60=rt60, damp_hz=damp_hz)
    out_len = len(mono) + len(ir_l) - 1
    n_fft = 1 << (out_len - 1).bit_length()

    sig_f = np.fft.rfft(mono, n=n_fft)
    wet_l = np.fft.irfft(sig_f * np.fft.rfft(ir_l, n=n_fft), n=n_fft)[:out_len]
    wet_r = np.fft.irfft(sig_f * np.fft.rfft(ir_r, n=n_fft), n=n_fft)[:out_len]

    dry = np.zeros(out_len, dtype=np.float32)
    dry[: len(mono)] = mono

    left = (1.0 - wet * 0.4) * dry + wet * wet_l
    right = (1.0 - wet * 0.4) * dry + wet * wet_r
    return np.stack([left, right], axis=-1).astype(np.float32)


def _stft_time_varying_filter(
    mono: np.ndarray,
    center_freqs_fn,
    bw_octaves: float = 1.05,
    n_fft: int = 2048,
    hop: int = 512,
) -> np.ndarray:
    """فیلتر میان‌گذر رزونانت متحرک در زمان با روش STFT Overlap-Add (پنجره Hann)."""
    n = len(mono)
    pad = n_fft
    padded = np.pad(mono, (pad, pad), mode="constant")
    win = np.hanning(n_fft).astype(np.float32)
    freqs = np.fft.rfftfreq(n_fft, d=1.0 / SAMPLE_RATE)
    log_f = np.log2(np.maximum(freqs, 10.0))

    n_frames = 1 + (len(padded) - n_fft) // hop
    out = np.zeros(len(padded), dtype=np.float32)
    norm = np.zeros(len(padded), dtype=np.float32)

    for m in range(n_frames):
        start = m * hop
        frame = padded[start : start + n_fft] * win
        center_sample = start + n_fft // 2 - pad
        u = float(np.clip(center_sample / max(n - 1, 1), 0.0, 1.0))

        fc = max(40.0, float(center_freqs_fn(u)))
        log_fc = math.log2(fc)
        mask = np.exp(-0.5 * ((log_f - log_fc) / bw_octaves) ** 2).astype(np.float32)
        mask[freqs < 30.0] = 0.0

        spec = np.fft.rfft(frame)
        filtered = np.fft.irfft(spec * mask, n=n_fft).astype(np.float32) * win
        out[start : start + n_fft] += filtered
        norm[start : start + n_fft] += win * win

    out = out / np.maximum(norm, 1e-6)
    return out[pad : pad + n].astype(np.float32)


def get_piano_note(semitone_offset: int, duration: float = 0.95, volume: float = 0.24) -> str:
    """
    مدل فیزیکی پیانوی آکوستیک نمدی (Felt Grand Piano) روی بسامد دقیق:
    f(k) = 440 * 2^(k/12) Hz
    """
    fname = os.path.join(SFX_DIR, f"felt_piano_k{semitone_offset:02d}_{int(duration * 100)}.wav")
    if os.path.exists(fname):
        return fname

    f0 = 440.0 * (2.0 ** (semitone_offset / 12.0))
    n = int(duration * SAMPLE_RATE)
    t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)

    B = 0.00024
    strike_pos = 1.0 / 7.1
    rng = np.random.default_rng(2000 + semitone_offset)

    detunes = [1.0, 1.00055, 0.99958]
    sig = np.zeros(n, dtype=np.float32)

    for k_partial in range(1, 11):
        fk_base = k_partial * f0 * math.sqrt(1.0 + B * (k_partial ** 2))
        if fk_base > 9500.0:
            break
        strike_gain = abs(math.sin(k_partial * math.pi * strike_pos))
        felt_rolloff = 1.0 / (k_partial ** 1.65)
        amp = strike_gain * felt_rolloff

        d_fast = 2.6 + 1.45 * (k_partial ** 1.35)
        d_slow = 0.95 + 0.42 * (k_partial ** 1.25)
        env_k = 0.62 * np.exp(-d_fast * t) + 0.38 * np.exp(-d_slow * t)

        partial_sum = np.zeros(n, dtype=np.float32)
        for dt_mult in detunes:
            ph = float(rng.uniform(0.0, 2.0 * math.pi))
            partial_sum += np.sin(2.0 * math.pi * (fk_base * dt_mult) * t + ph)
        sig += (amp / len(detunes)) * partial_sum * env_k

    hammer_noise = _fft_bandpass(rng.standard_normal(n).astype(np.float32), 90.0, 580.0, order=2)
    sig += 0.14 * hammer_noise * np.exp(-t / 0.011)

    attack = np.clip(t / 0.007, 0.0, 1.0) ** 1.3
    release = np.clip((duration - t) / 0.10, 0.0, 1.0)
    sig = _fft_lowpass(sig * attack * release, cutoff_hz=4200.0, order=2)

    stereo = _convolve_hall_reverb(sig, wet=0.28, rt60=1.45, damp_hz=3000.0)
    stereo = _normalize_stereo(stereo, target_peak=volume)
    return _write_stereo_wav(fname, stereo)


def get_soft_tick(pitch_hz: float = 560.0, volume: float = 0.15) -> str:
    """تیک کاملاً خشک، مدرن و چوبی (Tactile Wood/UI Micro-Click — بدون اکو و بدون صدای حباب)."""
    fname = os.path.join(SFX_DIR, f"dry_tick_{int(pitch_hz)}.wav")
    if os.path.exists(fname):
        return fname

    dur = 0.045
    n = int(dur * SAMPLE_RATE)
    t = np.linspace(0.0, dur, n, endpoint=False, dtype=np.float32)

    f_body = pitch_hz * 1.15
    body = (
        0.72 * np.sin(2.0 * math.pi * f_body * t) * np.exp(-t / 0.0085)
        + 0.28 * np.sin(2.0 * math.pi * (f_body * 2.756) * t) * np.exp(-t / 0.0032)
    )

    rng = np.random.default_rng(int(pitch_hz))
    snap = _fft_bandpass(rng.standard_normal(n).astype(np.float32), 900.0, 3400.0, order=2)
    snap *= np.exp(-t / 0.0018)

    sig = (body + 0.35 * snap) * np.clip(t / 0.0008, 0.0, 1.0)
    shift = 3
    right = np.concatenate([np.zeros(shift, dtype=np.float32), sig[:-shift]])
    stereo = _normalize_stereo(np.stack([sig, right], axis=-1), target_peak=volume)
    return _write_stereo_wav(fname, stereo)


def get_soft_thud(volume: float = 0.20) -> str:
    """صدای بم، خشک و گرم (Muted Felt Thump) برای خط‌زدن فرض‌های غلط — بدون اکو."""
    fname = os.path.join(SFX_DIR, "dry_thud.wav")
    if os.path.exists(fname):
        return fname

    dur = 0.115
    n = int(dur * SAMPLE_RATE)
    t = np.linspace(0.0, dur, n, endpoint=False, dtype=np.float32)

    inst_freq = 48.0 + 44.0 * np.exp(-t / 0.022)
    phase = 2.0 * math.pi * np.cumsum(inst_freq) / SAMPLE_RATE
    sub = np.sin(phase) * np.exp(-t / 0.028)

    rng = np.random.default_rng(88)
    knock = _fft_lowpass(rng.standard_normal(n).astype(np.float32), cutoff_hz=360.0, order=3)
    knock *= np.exp(-t / 0.010)

    sig = (0.85 * sub + 0.25 * knock) * np.clip(t / 0.003, 0.0, 1.0)
    stereo = _normalize_stereo(np.stack([sig, sig], axis=-1), target_peak=volume)
    return _write_stereo_wav(fname, stereo)


def get_velvet_whoosh(duration: float = 1.3, bright: bool = False, volume: float = 0.17) -> str:
    """ووش سینمایی واقعی با فیلتر میان‌گذر متحرک در زمان (STFT Dynamic Bandpass Sweep)."""
    tag = "bright" if bright else "warm"
    fname = os.path.join(SFX_DIR, f"sweep_whoosh_{tag}_{int(duration * 100)}.wav")
    if os.path.exists(fname):
        return fname

    n = int(duration * SAMPLE_RATE)
    t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
    u = t / duration

    rng = np.random.default_rng(307 if bright else 301)
    white = rng.standard_normal(n).astype(np.float32)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, d=1.0 / SAMPLE_RATE)
    pink = np.fft.irfft(spec / np.sqrt(np.maximum(freqs, 25.0)), n=n).astype(np.float32)

    if bright:
        fc_fn = lambda s: 210.0 + 1350.0 * (math.sin(math.pi * (s ** 0.85)) ** 1.8)
        bw = 0.85
    else:
        fc_fn = lambda s: 130.0 + 680.0 * (math.sin(math.pi * (s ** 0.88)) ** 1.9)
        bw = 0.95

    swept = _stft_time_varying_filter(pink, center_freqs_fn=fc_fn, bw_octaves=bw)
    sub_air = _fft_bandpass(pink, 55.0, 140.0, order=2)
    env = (np.sin(math.pi * (u ** 0.85)) ** 1.9).astype(np.float32)

    sig = (0.86 * swept / (np.max(np.abs(swept)) + 1e-8) + 0.18 * sub_air / (np.max(np.abs(sub_air)) + 1e-8)) * env

    pan = 0.5 + 0.28 * np.sin(math.pi * (u - 0.5))
    stereo = np.stack([sig * np.sqrt(1.0 - pan), sig * np.sqrt(pan)], axis=-1)
    stereo = _normalize_stereo(stereo, target_peak=volume)
    return _write_stereo_wav(fname, stereo)


def get_chord_swell(chord_type: str = "warm_d", duration: float = 2.6, volume: float = 0.18) -> str:
    """آکورد سینمایی آنالوگ (Warm Analog Pad Swell) با باز و بسته شدن فیلتر و ریورب سالن واقعی."""
    fname = os.path.join(SFX_DIR, f"analog_pad_{chord_type}_{int(duration * 100)}.wav")
    if os.path.exists(fname):
        return fname

    chords = {
        "warm_d": [146.83, 220.00, 293.66, 369.99, 440.00],       # Dmaj9 گرم
        "mystery_am": [110.00, 164.81, 220.00, 261.63, 329.63],   # Am9 عمیق و کنجکاوانه
        "golden_g": [196.00, 293.66, 392.00, 493.88, 587.33],     # Gmaj9 طلایی
        "cosmic_f": [174.61, 261.63, 329.63, 392.00, 523.25],     # Fmaj9 فضایی برای 2^(it)
    }
    freqs = chords.get(chord_type, chords["warm_d"])

    n = int(duration * SAMPLE_RATE)
    t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
    u = t / duration
    rng = np.random.default_rng(505)

    sig = np.zeros(n, dtype=np.float32)
    for i, f in enumerate(freqs):
        w = 1.0 / (1.0 + 0.22 * i)
        for dt_m in (0.9985, 1.0015):
            ph = float(rng.uniform(0.0, 2.0 * math.pi))
            base = np.sin(2.0 * math.pi * (f * dt_m) * t + ph)
            tri_warm = (
                base
                - (1.0 / 9.0) * np.sin(6.0 * math.pi * (f * dt_m) * t + 3 * ph)
                + (1.0 / 25.0) * np.sin(10.0 * math.pi * (f * dt_m) * t + 5 * ph)
            )
            sig += (w * 0.5) * tri_warm

    fc_fn = lambda s: 320.0 + 950.0 * (math.sin(math.pi * (s ** 0.78)) ** 1.5)
    filtered = _stft_time_varying_filter(sig, center_freqs_fn=fc_fn, bw_octaves=1.6)
    env = (np.sin(math.pi * (u ** 0.72)) ** 1.65).astype(np.float32)
    pad = filtered * env

    stereo = _convolve_hall_reverb(pad, wet=0.38, rt60=1.9, damp_hz=2600.0)
    stereo = _normalize_stereo(stereo, target_peak=volume)
    return _write_stereo_wav(fname, stereo)


def get_discovery_chime(variant: str = "bright", volume: float = 0.19) -> str:
    """دو نت ملایم سلستا با ریورب سالن واقعی برای لحظه‌های کشف."""
    fname = os.path.join(SFX_DIR, f"celesta_chime_{variant}.wav")
    if os.path.exists(fname):
        return fname

    pairs = {
        "bright": (523.25, 783.99),   # C5 -> G5
        "warm": (440.00, 659.25),     # A4 -> E5
        "purple": (587.33, 880.00),   # D5 -> A5
    }
    f1, f2 = pairs.get(variant, pairs["bright"])

    dur = 0.95
    n = int(dur * SAMPLE_RATE)
    t = np.linspace(0.0, dur, n, endpoint=False, dtype=np.float32)

    def celesta_note(t_arr, f):
        mask = t_arr >= 0
        out = np.zeros_like(t_arr)
        tm = t_arr[mask]
        val = (
            0.82 * np.sin(2.0 * math.pi * f * tm) * np.exp(-3.4 * tm)
            + 0.14 * np.sin(2.0 * math.pi * (2.0 * f) * tm) * np.exp(-7.5 * tm)
            + 0.04 * np.sin(2.0 * math.pi * (3.98 * f) * tm) * np.exp(-16.0 * tm)
        ) * np.clip(tm / 0.004, 0.0, 1.0)
        out[mask] = val
        return out

    sig = celesta_note(t, f1) + 0.85 * celesta_note(t - 0.095, f2)
    stereo = _convolve_hall_reverb(sig, wet=0.35, rt60=1.55, damp_hz=3200.0)
    stereo = _normalize_stereo(stereo, target_peak=volume)
    return _write_stereo_wav(fname, stereo)


def get_geiger_burst(num_clicks: int = 8, duration: float = 1.6, seed: int = 42, volume: float = 0.20) -> str:
    """صدای کاملاً خشک، تیز و واقعی شمارشگر گایگر بدون اکوی مصنوعی با جای‌گذاری استریوی سمت چپ."""
    fname = os.path.join(SFX_DIR, f"dry_geiger_{num_clicks}_{seed}.wav")
    if os.path.exists(fname):
        return fname

    n = int(duration * SAMPLE_RATE)
    left = np.zeros(n, dtype=np.float32)
    right = np.zeros(n, dtype=np.float32)
    rng = np.random.default_rng(seed)

    click_times = np.sort(rng.uniform(0.04, duration - 0.05, size=num_clicks))
    click_len = int(0.0022 * SAMPLE_RATE)
    tc = np.linspace(0.0, 0.0022, click_len, endpoint=False, dtype=np.float32)

    for ct in click_times:
        idx = int(ct * SAMPLE_RATE)
        if idx + click_len < n:
            amp = float(rng.uniform(0.55, 1.0))
            f_res = float(rng.uniform(2600.0, 4200.0))
            noise_burst = rng.standard_normal(click_len).astype(np.float32)
            pulse = amp * (0.65 * np.sin(2.0 * math.pi * f_res * tc) + 0.35 * noise_burst) * np.exp(-tc / 0.00028)
            pan = float(rng.uniform(0.28, 0.44))
            left[idx : idx + click_len] += pulse * math.sqrt(1.0 - pan)
            right[idx : idx + click_len] += pulse * math.sqrt(pan)

    stereo = _normalize_stereo(np.stack([left, right], axis=-1), target_peak=volume)
    return _write_stereo_wav(fname, stereo)


def get_chalk_write(duration: float = 0.65, seed: int = 12, volume: float = 0.13) -> str:
    """
    صدای بسیار نرم و لمسی کشیدن ماژیک گچی/گچ روی تخته سیاه مات (کاملاً خشک و زیر صدای نریشن).
    شامل ۳ تا ۴ حرکت کوتاه و طبیعی دست با فیلتر میان‌گذر گرم (850 تا 2600 هرتز).
    """
    fname = os.path.join(SFX_DIR, f"chalk_write_{int(duration * 100)}_{seed}.wav")
    if os.path.exists(fname):
        return fname

    n = int(duration * SAMPLE_RATE)
    t = np.linspace(0.0, duration, n, endpoint=False, dtype=np.float32)
    rng = np.random.default_rng(900 + seed)

    # بافت اصطکاک بسیار ریز ماژیک گچی روی سطح مات تخته
    white = rng.standard_normal(n).astype(np.float32)
    tex = _fft_bandpass(white, 850.0, 2650.0, order=3)
    # افزودن کمی بدنه چوبی/تخته‌ای نرم زیر اصطکاک
    board_body = _fft_bandpass(white, 240.0, 620.0, order=2)

    # پوش ریتمیک چند ضربه دست طبیعی هنگام نوشتن فرمول
    n_strokes = max(2, int(round(duration / 0.19)))
    env = np.zeros(n, dtype=np.float32)
    for s_i in range(n_strokes):
        c = (s_i + 0.5) / n_strokes + float(rng.uniform(-0.04, 0.04))
        w = (0.34 / n_strokes) * float(rng.uniform(0.85, 1.15))
        amp = float(rng.uniform(0.65, 1.0))
        u = t / duration
        env += amp * np.exp(-0.5 * ((u - c) / w) ** 2).astype(np.float32)

    global_fade = np.sin(math.pi * (t / duration)) ** 0.7
    sig = (0.78 * tex / (np.max(np.abs(tex)) + 1e-8) + 0.22 * board_body / (np.max(np.abs(board_body)) + 1e-8)) * env * global_fade

    # حرکت خیلی ملایم استریو از چپ به راست (دقیقاً هم‌جهت با نوشتن فرمول انگلیسی!)
    pan = 0.42 + 0.16 * (t / duration)
    stereo = np.stack([sig * np.sqrt(1.0 - pan), sig * np.sqrt(pan)], axis=-1)
    stereo = _normalize_stereo(stereo, target_peak=volume)
    return _write_stereo_wav(fname, stereo)
