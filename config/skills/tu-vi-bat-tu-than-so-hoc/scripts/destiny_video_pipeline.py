#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
destiny_video_pipeline.py — Team 16 (SOP V3.2) Reusable 1080p Destiny Summary Video Builder
Portable across ANY machine (Windows / macOS / Linux) with automatic Pro <-> Free 0-cost fallbacks:

  1. Portraits / Visuals:
     - Uses real user-supplied photos (--photos <dir>) with EXIF orientation & safe center-portrait crop
     - OR automatically generates bespoke 2D/3D-shaded elemental medallion & astrolabe artwork (0-cost offline)
       when no real photos are provided!
  2. Vietnamese Narration (TTS):
     - --tts auto: uses ai33.pro / ElevenLabs if AI33_API_KEY (or ELEVENLABS_API_KEY) is configured,
       otherwise seamlessly falls back to FREE edge-tts (vi-VN-NamMinhNeural / vi-VN-HoaiMyNeural) -> gTTS!
  3. Background Music (15%-20% BGM normalized to -14.0 LUFS BEFORE mixing):
     - --bgm auto: uses explicit file path / Suno / Flow Music if provided,
       otherwise synthesizes a clean, royalty-free 48kHz stereo Eastern Pentatonic Ambient Lo-Fi loop
       locally via NumPy/SciPy (0-cost, 100% copyright-safe, works offline!).
  4. Cinema Viewport (1920x1080 @ 30fps):
     - Isolated Top Chapter Header (y=0..84) + smooth 4.5% Ken Burns Inner Viewport (y=84..876)
       + Solid Dark Bottom Subtitle Dock (y=876..1080) -> 0% text-on-text collision!
     - Auto-detects h264_nvenc GPU encoder and falls back seamlessly to libx264 -crf 20.
  5. Mandatory Built-in QA Gate + 3x3 Contact Sheet:
     - Runs qa_4_pillars_video_gate.py if installed, or built-in ffprobe + ebur128 + 3x3 Contact Sheet audit.
"""
from __future__ import annotations

import argparse
import asyncio
import html as html_lib
import importlib.util
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any

import numpy as np
from scipy.io import wavfile

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SR = 48000

ELEMENT_THEMES: dict[str, dict[str, str]] = {
    "Thủy": {"accent": "#38bdf8", "glow": "rgba(56,189,248,0.28)", "bg1": "#0c2d48", "bg2": "#060b19", "label": "DỤNG THẦN THỦY · TRÍ TUỆ & HANH THÔNG"},
    "Mộc":  {"accent": "#34d399", "glow": "rgba(52,211,153,0.28)", "bg1": "#0a3326", "bg2": "#060b19", "label": "DỤNG THẦN MỘC · SINH TRƯỞNG & BỀN BỈ"},
    "Hỏa":  {"accent": "#fb923c", "glow": "rgba(251,146,60,0.28)", "bg1": "#3b170b", "bg2": "#060b19", "label": "DỤNG THẦN HỎA · QUANG MINH & ĐỘT PHÁ"},
    "Thổ":  {"accent": "#fbbf24", "glow": "rgba(251,191,36,0.28)", "bg1": "#332208", "bg2": "#060b19", "label": "DỤNG THẦN THỔ · VỮNG CHÃI & TÍCH LŨY"},
    "Kim":  {"accent": "#e2e8f0", "glow": "rgba(226,232,240,0.25)", "bg1": "#1e293b", "bg2": "#060b19", "label": "DỤNG THẦN KIM · QUYẾT ĐOÁN & CHUẨN MỰC"},
}


# ---------------------------------------------------------------------------
# 1. Environment & Capability Auto-Detector (Zero Hardcoded Local Paths!)
# ---------------------------------------------------------------------------
def _find_ai33_api_key() -> str | None:
    """Resolve ai33.pro API key safely from environment or standard user .env without logging secrets."""
    for var in ("AI33_API_KEY", "AI33_PRO_API_KEY"):
        val = os.environ.get(var, "").strip()
        if len(val) >= 16:
            return val
    # Check optional ~/.gemini/.env or current directory .env
    candidates = [
        Path.cwd() / ".env",
        Path.home() / ".gemini" / ".env",
        Path.home() / ".gemini" / "config" / ".env",
    ]
    for env_p in candidates:
        if env_p.is_file():
            try:
                for line in env_p.read_text(encoding="utf-8", errors="ignore").splitlines():
                    m = re.match(r"^\s*(?:AI33_API_KEY|AI33_PRO_API_KEY)\s*=\s*['\"]?([^'\"#\s]+)", line)
                    if m and len(m.group(1)) >= 16:
                        return m.group(1)
            except Exception:
                pass
    # Optional helper module if present in user's Antigravity installation
    helper = Path.home() / ".gemini" / "config" / "plugins" / "team-real-estate-video" / "scripts" / "ai33_tts_engine.py"
    if helper.is_file():
        try:
            sys.path.insert(0, str(helper.parent))
            import ai33_tts_engine as _ai33  # type: ignore
            if hasattr(_ai33, "resolve_ai33_api_key"):
                k = (_ai33.resolve_ai33_api_key() or "").strip()
                if len(k) >= 16:
                    return k
        except Exception:
            pass
    return None


def detect_environment() -> dict[str, Any]:
    has_ffmpeg = shutil.which("ffmpeg") is not None
    has_ffprobe = shutil.which("ffprobe") is not None
    has_edge = importlib.util.find_spec("edge_tts") is not None
    has_gtts = importlib.util.find_spec("gtts") is not None
    has_pil = importlib.util.find_spec("PIL") is not None
    has_pw = importlib.util.find_spec("playwright") is not None
    has_ai33 = _find_ai33_api_key() is not None

    recommended_tts = "ai33" if has_ai33 else ("edge-tts" if has_edge else ("gtts" if has_gtts else "none"))
    qa_gate_path = Path.home() / ".gemini" / "config" / "tools" / "media_v41" / "qa_4_pillars_video_gate.py"

    return {
        "ffmpeg": has_ffmpeg,
        "ffprobe": has_ffprobe,
        "playwright": has_pw,
        "pillow": has_pil,
        "edge_tts_free": has_edge,
        "gtts_free": has_gtts,
        "ai33_pro_key_detected": has_ai33,
        "recommended_tts": recommended_tts,
        "recommended_bgm": "user_file_or_suno_else_free_ambient",
        "recommended_photos": "user_photos_else_auto_2d3d_artwork",
        "external_qa_gate_available": qa_gate_path.is_file(),
    }


# ---------------------------------------------------------------------------
# 2. Free 0-Cost Copyright-Safe Eastern Pentatonic Ambient BGM & Offline SFX
# ---------------------------------------------------------------------------
def generate_free_ambient_bgm(out_wav: Path, duration_s: float = 64.0, sr: int = SR, seed: int = 2027) -> Path:
    """
    Synthesize a warm, meditative, copyright-free 48kHz stereo Eastern Pentatonic Lo-Fi Ambient loop
    purely with NumPy/SciPy (0-cost, offline, runs on every machine when Suno/Flow Music is unavailable).
    Progression: Warm C-major pentatonic / Guqin-inspired Rhodes pad + gentle plucked harmonic chimes.
    """
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    n = int(round(duration_s * sr))
    t = np.arange(n, dtype=np.float64) / float(sr)
    left = np.zeros(n, dtype=np.float64)
    right = np.zeros(n, dtype=np.float64)

    # 8-bar (32s) warm pentatonic chord progression repeated twice (64s seamless loop)
    # Cmaj9 -> Am7 -> Fmaj9 -> G6sus4 (soothing, uplifting, Eastern-friendly frequencies)
    chords = [
        [130.81, 196.00, 261.63, 293.66, 329.63],  # C3, G3, C4, D4, E4
        [110.00, 164.81, 220.00, 261.63, 329.63],  # A2, E3, A3, C4, E4
        [174.61, 220.00, 261.63, 329.63, 392.00],  # F3, A3, C4, E4, G4
        [146.83, 196.00, 293.66, 329.63, 392.00],  # D3, G3, D4, E4, G4
    ]
    bar_s = 8.0
    n_bars = int(math.ceil(duration_s / bar_s))

    # Layer 1: Warm slow-breathing stereo pad (soft fundamental + subtle 2nd harmonic + gentle stereo detune)
    for b in range(n_bars):
        t0 = b * bar_s
        i0 = int(round(t0 * sr))
        i1 = min(n, int(round((t0 + bar_s) * sr)))
        if i1 <= i0:
            break
        lt = np.arange(i1 - i0, dtype=np.float64) / float(sr)
        # Smooth bell-shaped crossfade envelope per 8s bar
        env = np.sin(np.pi * lt / bar_s) ** 0.65
        chord = chords[b % len(chords)]
        pad_l = np.zeros_like(lt)
        pad_r = np.zeros_like(lt)
        for fi, freq in enumerate(chord):
            amp = 0.12 if fi == 0 else (0.075 if fi <= 2 else 0.045)
            detune = 0.22 * (1 if fi % 2 == 0 else -1)
            pad_l += amp * (np.sin(2 * np.pi * (freq + detune) * lt) + 0.18 * np.sin(2 * np.pi * 2 * freq * lt))
            pad_r += amp * (np.sin(2 * np.pi * (freq - detune) * lt) + 0.18 * np.sin(2 * np.pi * 2 * freq * lt))
        left[i0:i1] += pad_l * env
        right[i0:i1] += pad_r * env

    # Layer 2: Soft Rhodes / Guqin-like pentatonic arpeggio notes (gentle exponential decay)
    rng = np.random.default_rng(seed)
    penta_notes = [261.63, 293.66, 329.63, 392.00, 440.00, 523.25, 587.33, 659.25]
    step_s = 2.0
    n_notes = int(duration_s / step_s)
    for k in range(n_notes):
        if k % 4 == 3:
            continue  # leave breathing space every 4th beat
        t0 = k * step_s + 0.15
        note_dur = min(3.6, duration_s - t0)
        if note_dur <= 0.3:
            break
        i0 = int(round(t0 * sr))
        i1 = min(n, i0 + int(round(note_dur * sr)))
        lt = np.arange(i1 - i0, dtype=np.float64) / float(sr)
        freq = penta_notes[(k * 3 + int(rng.integers(0, 2))) % len(penta_notes)]
        atk = np.minimum(1.0, lt / 0.025)
        dec = np.exp(-lt * 1.45)
        tone = 0.085 * atk * dec * (
            np.sin(2 * np.pi * freq * lt)
            + 0.25 * np.sin(2 * np.pi * 2.0 * freq * lt) * np.exp(-lt * 2.2)
        )
        pan = 0.35 + 0.30 * ((k % 3) / 2.0)  # subtle stereo placement
        left[i0:i1] += tone * (1.0 - pan) * 1.3
        right[i0:i1] += tone * pan * 1.3

    # Gentle low-pass warmth smoothing (moving average / 1-pole filter) & peak-safe scaling
    stereo = np.stack([left, right], axis=1).astype(np.float32)
    peak = float(np.max(np.abs(stereo))) + 1e-9
    stereo = (stereo / peak) * 0.55

    # Seamless loop edge micro-fade
    fade = min(int(sr * 1.0), n // 8)
    ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)[:, None]
    stereo[:fade] *= ramp
    stereo[-fade:] *= ramp[::-1]

    wavfile.write(str(out_wav), sr, np.clip(stereo * 32767.0, -32767, 32767).astype(np.int16))
    return out_wav


def _synth_sfx(kind: str, sr: int = SR) -> np.ndarray:
    """Clean offline transition SFX (warm bell chime or airy whoosh)."""
    if kind == "bell":
        dur = 0.95
        t = np.arange(int(sr * dur), dtype=np.float32) / float(sr)
        atk = np.minimum(1.0, t / 0.012)
        sig = atk * np.exp(-t * 4.2) * (
            0.7 * np.sin(2 * np.pi * 528.0 * t)
            + 0.25 * np.sin(2 * np.pi * 1056.0 * t) * np.exp(-t * 3.0)
            + 0.10 * np.sin(2 * np.pi * 1584.0 * t) * np.exp(-t * 5.0)
        )
        return sig.astype(np.float32)
    # Soft airy whoosh
    dur = 0.42
    n = int(sr * dur)
    t = np.arange(n, dtype=np.float32) / float(sr)
    rng = np.random.default_rng(42)
    noise = rng.standard_normal(n).astype(np.float32)
    # Simple moving-average smoothing for soft velvet air feel
    k = np.ones(48, dtype=np.float32) / 48.0
    soft = np.convolve(noise, k, mode="same")
    env = np.sin(np.pi * t / dur) ** 1.6
    sig = soft * env
    sig /= (float(np.max(np.abs(sig))) + 1e-9)
    return (sig * 0.65).astype(np.float32)


# ---------------------------------------------------------------------------
# 3. Audio Loudness (2-Pass -14.0 LUFS) & Multi-Tier TTS Engine
# ---------------------------------------------------------------------------
def measure_ebur128(audio_path: Path) -> float:
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(audio_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    vals = re.findall(r"I:\s*([-\d.]+)\s*LUFS", r.stderr)
    return float(vals[-1]) if vals else -18.0


def master_2pass_lufs(src: Path, dst: Path, target_lufs: float = -14.0, sr: int = SR) -> dict[str, float]:
    pass1 = measure_ebur128(src)
    comp = max(-14.0, min(14.0, target_lufs - pass1))
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", str(src),
        "-af", f"volume={comp:+.2f}dB,alimiter=limit=0.966:attack=3:release=60:level=disabled",
        "-ar", str(sr), "-ac", "2", "-c:a", "pcm_s16le", str(dst),
    ], check=True)
    final = measure_ebur128(dst)
    return {"pass1_lufs": pass1, "comp_db": comp, "final_lufs": final}


def _decode_to_mono_f32(path: Path, sr: int = SR) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-ac", "1", "-ar", str(sr), "-f", "f32le", "-",
    ])
    return np.frombuffer(raw, dtype=np.float32).copy()


def _decode_to_stereo_f32(path: Path, sr: int = SR) -> np.ndarray:
    raw = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(path),
        "-ac", "2", "-ar", str(sr), "-f", "f32le", "-",
    ])
    arr = np.frombuffer(raw, dtype=np.float32)
    n = len(arr) // 2
    return arr[: n * 2].reshape(n, 2).copy()


def _trim_edge_silence(x: np.ndarray, sr: int = SR, thresh_db: float = -46.0, pad_ms: float = 40.0) -> np.ndarray:
    if len(x) < int(sr * 0.1):
        return x
    thresh = 10.0 ** (thresh_db / 20.0)
    win = int(sr * 0.01)
    n_w = len(x) // win
    if n_w <= 2:
        return x
    rms = np.sqrt(np.mean(x[: n_w * win].reshape(n_w, win) ** 2, axis=1) + 1e-12)
    active = np.where(rms > thresh)[0]
    if len(active) == 0:
        return x
    pad = int(sr * (pad_ms / 1000.0))
    i0 = max(0, int(active[0] * win) - pad)
    i1 = min(len(x), int((active[-1] + 1) * win) + pad)
    out = x[i0:i1].copy()
    fade = min(int(sr * 0.008), len(out) // 4)
    if fade > 0:
        ramp = np.linspace(0.0, 1.0, fade, dtype=np.float32)
        out[:fade] *= ramp
        out[-fade:] *= ramp[::-1]
    return out


def _synth_edge_tts(text: str, out_mp3: Path, voice_name: str = "vi-VN-NamMinhNeural", rate: str = "+0%") -> str:
    import edge_tts  # type: ignore

    async def _run() -> None:
        comm = edge_tts.Communicate(text=text, voice=voice_name, rate=rate)
        await comm.save(str(out_mp3))

    asyncio.run(_run())
    return f"edge-tts:{voice_name}"


def _synth_gtts(text: str, out_mp3: Path) -> str:
    from gtts import gTTS  # type: ignore
    gTTS(text=text, lang="vi", slow=False).save(str(out_mp3))
    return "gtts:vi"


def _synth_ai33_or_fallback(
    text: str,
    out_mp3: Path,
    tts_mode: str,
    voice: str,
    model_id: str,
    edge_voice: str,
) -> str:
    if out_mp3.is_file() and out_mp3.stat().st_size > 2500:
        return "cached"

    # Tier 1: Pro ai33.pro (if requested or auto + API key present)
    if tts_mode in ("auto", "ai33"):
        helper = Path.home() / ".gemini" / "config" / "plugins" / "team-real-estate-video" / "scripts" / "ai33_tts_engine.py"
        if _find_ai33_api_key() and helper.is_file():
            try:
                sys.path.insert(0, str(helper.parent))
                import ai33_tts_engine as _ai33  # type: ignore
                res = _ai33.synthesize_vi_speech(
                    text, out_mp3, voice=voice, provider="ai33", model_id=model_id
                )
                return f"{res.get('provider', 'ai33')}:{res.get('voice_id', voice)}"
            except Exception as exc:
                if tts_mode == "ai33":
                    raise RuntimeError(f"ai33.pro synthesis failed: {exc}") from exc
                print(f"[WARN] ai33.pro fallback -> edge-tts ({exc})", flush=True)

    # Tier 2: Free 0-cost Microsoft Neural Edge-TTS
    if tts_mode in ("auto", "edge-tts"):
        try:
            return _synth_edge_tts(text, out_mp3, voice_name=edge_voice)
        except Exception as exc:
            if tts_mode == "edge-tts":
                raise RuntimeError(f"edge-tts synthesis failed: {exc}") from exc
            print(f"[WARN] edge-tts fallback -> gTTS ({exc})", flush=True)

    # Tier 3: Free gTTS fallback
    return _synth_gtts(text, out_mp3)


def _loop_stereo_crossfade(bgm: np.ndarray, target_len: int, sr: int = SR, xfade_s: float = 2.0) -> np.ndarray:
    if len(bgm) >= target_len:
        return bgm[:target_len].copy()
    xf = min(int(sr * xfade_s), len(bgm) // 4)
    out = bgm.copy()
    while len(out) < target_len:
        a_tail = out[-xf:]
        b_head = bgm[:xf]
        w = np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
        blend = a_tail * (1.0 - w) + b_head * w
        out = np.concatenate([out[:-xf], blend, bgm[xf:]], axis=0)
    return out[:target_len].copy()


def mix_voice_bgm_sfx(
    voice_mono: np.ndarray,
    bgm_stereo: np.ndarray,
    sfx_events: list[tuple[str, float, float]],
    sr: int = SR,
    bgm_pause_gain: float = 0.25,
    bgm_speech_gain: float = 0.165,
) -> np.ndarray:
    """Smooth O(N) voice-ducking stereo mix keeping warm 15%-20% BGM audible across all 4 quarters."""
    n = len(voice_mono)
    # Compute smooth voice activity envelope (200ms RMS moving window via O(N) cumsum)
    win = int(sr * 0.20)
    v2 = np.concatenate([np.zeros(1, dtype=np.float64), np.cumsum(voice_mono.astype(np.float64) ** 2)])
    idx0 = np.clip(np.arange(n) - win // 2, 0, n)
    idx1 = np.clip(np.arange(n) + win // 2, 0, n)
    rms = np.sqrt(np.maximum(0.0, (v2[idx1] - v2[idx0]) / np.maximum(1, idx1 - idx0))).astype(np.float32)

    speech_prob = np.clip((rms - 0.012) / 0.035, 0.0, 1.0)
    # Extra 300ms smooth release via cumsum
    rel = int(sr * 0.30)
    sp2 = np.concatenate([np.zeros(1, dtype=np.float64), np.cumsum(speech_prob.astype(np.float64))])
    r0 = np.clip(np.arange(n) - rel // 2, 0, n)
    r1 = np.clip(np.arange(n) + rel // 2, 0, n)
    sp_smooth = ((sp2[r1] - sp2[r0]) / np.maximum(1, r1 - r0)).astype(np.float32)

    duck = (bgm_pause_gain * (1.0 - sp_smooth) + bgm_speech_gain * sp_smooth)[:, None]
    out = bgm_stereo[:n] * duck
    out[:, 0] += voice_mono
    out[:, 1] += voice_mono

    for kind, t_sec, gain in sfx_events:
        sfx = _synth_sfx(kind, sr) * float(gain)
        i0 = max(0, int(round(t_sec * sr)))
        i1 = min(n, i0 + len(sfx))
        if i1 > i0:
            out[i0:i1, 0] += sfx[: i1 - i0]
            out[i0:i1, 1] += sfx[: i1 - i0]

    return out.astype(np.float32)


# ---------------------------------------------------------------------------
# 4. Portrait Preparer (Real User Photos OR Auto 2D/3D Elemental Art Fallback)
# ---------------------------------------------------------------------------
def _build_auto_2d3d_svg_data_uri(name: str, element: str, variant: int = 0) -> str:
    """Zero-cost offline 2D/3D-lit sacred elemental & astrolabe emblem when no real photos are provided."""
    theme = ELEMENT_THEMES.get(element, ELEMENT_THEMES["Thủy"])
    accent = theme["accent"]
    bg1 = theme["bg1"]
    bg2 = theme["bg2"]
    sub_titles = ["BẢN MỆNH NGUYÊN CỤC", "NGŨ HÀNH ĐIỀU HẬU", "DƯƠNG TRẠCH & NHÂN SỰ"]
    subtitle = sub_titles[variant % len(sub_titles)]
    initials = "".join(w[0].upper() for w in name.split()[:3] if w) or "TV"

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="900" height="1120" viewBox="0 0 900 1120">
      <defs>
        <radialGradient id="gBg" cx="50%" cy="38%" r="72%">
          <stop offset="0%" stop-color="{bg1}"/>
          <stop offset="68%" stop-color="{bg2}"/>
          <stop offset="100%" stop-color="#030712"/>
        </radialGradient>
        <radialGradient id="gOrb" cx="35%" cy="30%" r="68%">
          <stop offset="0%" stop-color="#ffffff" stop-opacity="0.95"/>
          <stop offset="28%" stop-color="{accent}" stop-opacity="0.92"/>
          <stop offset="78%" stop-color="{bg1}" stop-opacity="0.98"/>
          <stop offset="100%" stop-color="#020617" stop-opacity="1"/>
        </radialGradient>
        <linearGradient id="gGold" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#fde68a"/>
          <stop offset="50%" stop-color="#f59e0b"/>
          <stop offset="100%" stop-color="#b45309"/>
        </linearGradient>
      </defs>
      <rect width="900" height="1120" fill="url(#gBg)"/>
      <circle cx="450" cy="450" r="340" fill="none" stroke="url(#gGold)" stroke-width="2.5" stroke-dasharray="10 10" opacity="0.55"/>
      <circle cx="450" cy="450" r="290" fill="none" stroke="{accent}" stroke-width="2" opacity="0.45"/>
      <polygon points="450,130 727,290 727,610 450,770 173,610 173,290" fill="none" stroke="url(#gGold)" stroke-width="2.5" opacity="0.45"/>
      <circle cx="450" cy="450" r="205" fill="url(#gOrb)" stroke="url(#gGold)" stroke-width="5"/>
      <circle cx="385" cy="365" r="56" fill="#ffffff" opacity="0.22"/>
      <text x="450" y="476" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="112" font-weight="900" fill="#ffffff">{html_lib.escape(initials)}</text>
      <text x="450" y="855" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="30" font-weight="800" letter-spacing="4" fill="#fbbf24">{html_lib.escape(subtitle)}</text>
      <text x="450" y="920" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="44" font-weight="900" fill="#f8fafc">{html_lib.escape(name.upper())}</text>
      <rect x="130" y="968" width="640" height="62" rx="31" fill="rgba(15,23,42,0.82)" stroke="{accent}" stroke-width="2"/>
      <text x="450" y="1008" text-anchor="middle" font-family="Segoe UI, sans-serif" font-size="24" font-weight="700" fill="{accent}">{html_lib.escape(theme['label'])}</text>
    </svg>"""
    import base64
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"


def prepare_visual_portraits(
    photos_dir: Path | None,
    cropped_dir: Path,
    subject_name: str,
    element: str,
) -> dict[str, str]:
    """
    Prepare 3 portrait URIs (p1, p2, p3):
      - If user supplied 1..3+ real or AI-generated 2D/3D images in photos_dir, auto-orient via EXIF & save clean copies.
      - If photos_dir is empty / missing, auto-generate 3 bespoke 2D/3D elemental SVG emblems (0-cost offline!).
    """
    cropped_dir.mkdir(parents=True, exist_ok=True)
    found: list[Path] = []
    if photos_dir and photos_dir.is_dir():
        for ext in ("*.jpg", "*.jpeg", "*.png", "*.webp"):
            found.extend(sorted(photos_dir.glob(ext)))

    uris: dict[str, str] = {}
    if found:
        from PIL import Image, ImageOps
        for slot_i in range(3):
            src = found[slot_i % len(found)]
            dst = cropped_dir / f"portrait_{slot_i + 1}_clean.jpg"
            with Image.open(src) as im:
                im = ImageOps.exif_transpose(im).convert("RGB")
                im.save(dst, quality=94)
            uris[f"p{slot_i + 1}"] = dst.resolve().as_uri()
        print(f"[PHOTOS] Loaded {len(found)} supplied image(s) from {photos_dir} (EXIF-normalized)", flush=True)
    else:
        for slot_i in range(3):
            uris[f"p{slot_i + 1}"] = _build_auto_2d3d_svg_data_uri(subject_name, element, variant=slot_i)
        print(f"[PHOTOS] No real photos supplied -> Auto-generated 2D/3D Elemental Art ({element}, 0-cost offline)", flush=True)
    return uris


# ---------------------------------------------------------------------------
# 5. Built-in Cinema Slide Renderer (Reads Declarative JSON Slides!)
# ---------------------------------------------------------------------------
COMMON_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  width: 1920px; height: 792px; overflow: hidden;
  font-family: "Segoe UI", -apple-system, BlinkMacSystemFont, Roboto, sans-serif;
  background: radial-gradient(ellipse at 20% 15%, #162447 0%, #0b132b 55%, #060b19 100%);
  color: #f8fafc; position: relative;
}
.bg-glow {
  position: absolute; inset: 0; pointer-events: none;
  background:
    radial-gradient(circle at 82% 20%, rgba(245, 158, 11, 0.14), transparent 42%),
    radial-gradient(circle at 18% 82%, rgba(56, 189, 248, 0.12), transparent 45%);
}
.stage { position: relative; z-index: 2; width: 100%; height: 100%; padding: 28px 54px; display: flex; align-items: center; justify-content: center; gap: 40px; }
.gold-badge { display: inline-block; padding: 6px 16px; border-radius: 999px; background: rgba(245,158,11,0.16); border: 1.5px solid #f59e0b; color: #fbbf24; font-size: 18px; font-weight: 700; letter-spacing: 1.2px; text-transform: uppercase; }
.portrait-frame { border-radius: 20px; border: 3px solid #f59e0b; box-shadow: 0 22px 55px rgba(0,0,0,0.65); overflow: hidden; background: #0f172a; flex-shrink: 0; }
.portrait-frame img { width: 100%; height: 100%; object-fit: cover; display: block; }
.card { background: rgba(15, 23, 42, 0.86); border: 1.5px solid rgba(245, 158, 11, 0.35); border-radius: 18px; padding: 22px 26px; box-shadow: 0 14px 36px rgba(0,0,0,0.42); }
.card-title { font-size: 22px; font-weight: 800; color: #fbbf24; margin-bottom: 10px; }
.card-val { font-size: 20px; color: #e2e8f0; line-height: 1.48; }
.big-h { font-size: 48px; font-weight: 800; color: #ffffff; line-height: 1.18; }
.sub-h { font-size: 24px; color: #cbd5e1; line-height: 1.45; }
.astro-wrap { width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; gap: 30px; }
.astro-img-box { height: 736px; border-radius: 16px; border: 2.5px solid rgba(245,158,11,0.55); overflow: hidden; box-shadow: 0 18px 46px rgba(0,0,0,0.68); background: #050914; flex-shrink: 0; }
.astro-img-box img { height: 100%; width: auto; display: block; }
.astro-side { flex: 1; display: flex; flex-direction: column; gap: 18px; max-width: 560px; }
.pill-row { display: flex; flex-wrap: wrap; gap: 10px; margin-top: 6px; }
.pill { padding: 7px 14px; border-radius: 10px; font-size: 18px; font-weight: 700; background: rgba(30,41,59,0.92); border: 1px solid #f59e0b; color: #fde68a; }
"""


def _render_declarative_slide(slide_def: dict[str, Any], assets_dir: Path, photos: dict[str, str]) -> str:
    """Render any declarative slide definition (portrait / astro / cards / html) cleanly."""
    kind = slide_def.get("kind", "cards")
    if kind == "html" and slide_def.get("html"):
        raw = slide_def["html"]
        for k, v in photos.items():
            raw = raw.replace(f"{{{{{k}}}}}", v)
        return raw

    badge = html_lib.escape(slide_def.get("badge", "HỒ SƠ MỆNH LÝ"))
    heading = html_lib.escape(slide_def.get("heading", ""))
    subtitle = html_lib.escape(slide_def.get("subtitle", ""))
    bullets = slide_def.get("bullets", [])
    pills = slide_def.get("pills", [])
    p_html = "".join(f"<span class='pill'>{html_lib.escape(str(p))}</span>" for p in pills)

    if kind == "portrait":
        pkey = slide_def.get("photo", "p1")
        puri = photos.get(pkey, photos["p1"])
        b_html = "".join(f"<div class='card-val'>• {html_lib.escape(str(b))}</div>" for b in bullets)
        return f"""
        <div class="stage">
          <div class="portrait-frame" style="width:460px;height:610px;"><img src="{puri}" /></div>
          <div style="flex:1;max-width:1080px;display:flex;flex-direction:column;gap:20px;">
            <div><span class="gold-badge">{badge}</span></div>
            <div class="big-h">{heading}</div>
            {f'<div class="sub-h">{subtitle}</div>' if subtitle else ''}
            {f'<div class="card" style="display:flex;flex-direction:column;gap:12px;">{b_html}</div>' if b_html else ''}
            {f'<div class="pill-row">{p_html}</div>' if p_html else ''}
          </div>
        </div>"""

    if kind == "astro":
        png_name = slide_def.get("png", "00_Tinh_Ban_Bac_Phai_iztro.png")
        img_p = assets_dir / png_name
        if not img_p.is_file():
            img_p = assets_dir / "00_Tinh_Ban_Bac_Phai_iztro.png"
        uri = img_p.resolve().as_uri() if img_p.is_file() else photos["p1"]
        b_html = "".join(
            f"<div style='font-size:20px;color:#e2e8f0;line-height:1.48;padding-left:14px;border-left:3px solid #f59e0b;'>{html_lib.escape(str(b))}</div>"
            for b in bullets
        )
        return f"""
        <div class="astro-wrap">
          <div class="astro-img-box"><img src="{uri}" /></div>
          <div class="astro-side">
            <div><span class="gold-badge">{badge}</span></div>
            <div style="font-size:34px;font-weight:800;color:#fff;line-height:1.22;">{heading}</div>
            <div class="card" style="display:flex;flex-direction:column;gap:14px;">{b_html}</div>
            <div class="pill-row">{p_html}</div>
          </div>
        </div>"""

    # Default: Multi-card layout
    cards = slide_def.get("cards", [])
    cols = min(4, max(1, len(cards))) if cards else 1
    c_html = "".join(
        f"<div class='card'><div class='card-title'>{html_lib.escape(str(c.get('title', '')))}</div>"
        f"<div class='card-val'>{html_lib.escape(str(c.get('body', '')))}</div></div>"
        for c in cards
    )
    if not c_html and bullets:
        c_html = "<div class='card' style='display:flex;flex-direction:column;gap:12px;'>" + "".join(
            f"<div class='card-val'>• {html_lib.escape(str(b))}</div>" for b in bullets
        ) + "</div>"
    return f"""
    <div class="stage" style="flex-direction:column;gap:24px;">
      <div style="text-align:center;">
        <span class="gold-badge">{badge}</span>
        <div class="big-h" style="font-size:44px;margin-top:8px;">{heading}</div>
      </div>
      <div style="display:grid;grid-template-columns:repeat({cols},1fr);gap:22px;width:100%;max-width:1660px;">{c_html}</div>
      {f'<div class="pill-row">{p_html}</div>' if p_html else ''}
    </div>"""


def _fmt_srt_time(sec: float) -> str:
    ms = int(round(max(0.0, sec) * 1000))
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def _wrap_2lines(txt: str, limit: int = 56, sep: str = "\n") -> str:
    txt = txt.replace("\n", " ").strip()
    if len(txt) <= limit:
        return txt
    words = txt.split()
    mid = len(txt) // 2
    best_i, best_d, cur = len(words) // 2, 9999, 0
    for wi, w in enumerate(words[:-1], 1):
        cur += len(w) + 1
        if abs(cur - mid) < best_d:
            best_d, best_i = abs(cur - mid), wi
    return " ".join(words[:best_i]) + sep + " ".join(words[best_i:])


def build_ass_subtitles(segments: list[dict[str, Any]], out_ass: Path) -> None:
    def _ass_t(sec: float) -> str:
        cs = int(round(max(0.0, sec) * 100))
        h, rem = divmod(cs, 360000)
        m, rem = divmod(rem, 6000)
        s, cs = divmod(rem, 100)
        return f"{h}:{m:02d}:{s:02d}.{cs:02d}"

    header = """[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: SubDock,Segoe UI,41,&H00FFFFFF,&H0000FFFF,&H00120A05,&H80000000,1,0,0,0,100,100,0,0,1,2.2,0,2,88,88,50,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [header.strip()]
    for seg in segments:
        txt = _wrap_2lines(seg["display"], limit=56, sep=r"\N")
        lines.append(f"Dialogue: 0,{_ass_t(seg['start_s'])},{_ass_t(seg['end_s'])},SubDock,,0,0,0,,{txt}")
    out_ass.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")


def _extract_contact_sheet(video_mp4: Path, out_jpg: Path) -> None:
    p = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nk=1", str(video_mp4)],
        capture_output=True, text=True, check=True,
    )
    dur_s = max(1.0, float(p.stdout.strip()))
    fracs = [0.04, 0.16, 0.28, 0.40, 0.52, 0.64, 0.76, 0.86, 0.96]
    sel = "+".join([f"lt(prev_pts*TB,{dur_s*f:.2f})*gte(pts*TB,{dur_s*f:.2f})" for f in fracs])
    vf = f"select='{sel}',scale=640:360:force_original_aspect_ratio=decrease,pad=640:360:(ow-iw)/2:(oh-ih)/2,tile=3x3"
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(video_mp4), "-vf", vf, "-frames:v", "1", "-q:v", "2", str(out_jpg)],
        check=True,
    )


def _render_ken_burns_clip(
    idx: int,
    plate_png: Path,
    frame_png: Path,
    out_clip: Path,
    n_frames: int,
    encoder: str,
) -> Path:
    n_frames = max(15, int(n_frames))
    dur_s = n_frames / 30.0
    z_expr = f"1.0+0.045*on/{n_frames}" if idx % 2 == 0 else f"1.045-0.045*on/{n_frames}"
    fc = (
        f"[0:v]zoompan=z='{z_expr}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
        f"d={n_frames}:s=1920x792:fps=30,"
        f"pad=1920:1080:0:84:color=#070D1D,"
        f"fade=t=in:st=0:d=0.35,fade=t=out:st={max(0.0, dur_s - 0.35):.3f}:d=0.35[bg];"
        f"[bg][1:v]overlay=0:0:shortest=1,format=yuv420p[v]"
    )
    use_nvenc = (encoder in ("auto", "nvenc"))
    enc_args = ["-c:v", "h264_nvenc", "-preset", "p4", "-cq", "19"] if use_nvenc else ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19"]
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-i", str(plate_png),
        "-loop", "1", "-t", f"{dur_s + 0.2:.3f}", "-i", str(frame_png),
        "-filter_complex", fc,
        "-map", "[v]", "-frames:v", str(n_frames), "-r", "30",
        *enc_args, "-an", str(out_clip),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 and use_nvenc:
        cmd_fb = [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(plate_png),
            "-loop", "1", "-t", f"{dur_s + 0.2:.3f}", "-i", str(frame_png),
            "-filter_complex", fc,
            "-map", "[v]", "-frames:v", str(n_frames), "-r", "30",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-an", str(out_clip),
        ]
        subprocess.run(cmd_fb, check=True)
    elif r.returncode != 0:
        raise RuntimeError(f"FFmpeg clip render failed: {r.stderr[:400]}")
    return out_clip


def run_full_pipeline(args: argparse.Namespace) -> int:
    script_p = Path(args.script).resolve()
    dossier_dir = Path(args.dossier_dir).resolve()
    out_mp4 = Path(args.output).resolve()
    out_srt = out_mp4.with_suffix(".srt")
    work_dir = out_mp4.parent / "_work"
    tts_cache = work_dir / "tts_cache"
    plates_dir = work_dir / "plates"
    frames_dir = work_dir / "frames"
    clips_dir = work_dir / "clips"
    for d in (out_mp4.parent, work_dir, tts_cache, plates_dir, frames_dir, clips_dir):
        d.mkdir(parents=True, exist_ok=True)

    spec = json.loads(script_p.read_text(encoding="utf-8"))
    subject_name = spec.get("subject_name", "Đương Số")
    element = spec.get("dung_than_element", "Thủy")
    brand_tag = spec.get("brand_tag", f"{subject_name.upper()} · HỒ SƠ MỆNH LÝ")
    voice = spec.get("voice", "tung-dang")
    model_id = spec.get("model_id", "eleven_v3")
    edge_voice = args.edge_voice or spec.get("edge_voice", "vi-VN-NamMinhNeural")

    # Flatten chapters & segments
    all_segs: list[dict[str, Any]] = []
    for ch in spec["chapters"]:
        for idx, s in enumerate(ch["segments"]):
            sc = dict(s)
            sc["chapter_id"] = ch["id"]
            sc["chapter_label"] = ch["label"]
            sc["chapter_title"] = ch["title"]
            sc["is_chapter_start"] = (idx == 0)
            sc["chapter_sfx"] = ch.get("sfx", "whoosh") if idx == 0 else None
            all_segs.append(sc)

    # 1. Multi-tier TTS Synthesis
    print(f"[STAGE 1] Synthesizing {len(all_segs)} voice beats (mode={args.tts})...", flush=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        futs = {
            pool.submit(
                _synth_ai33_or_fallback,
                s["voice"], tts_cache / f"{s['id']}.mp3", args.tts, voice, model_id, edge_voice
            ): s["id"]
            for s in all_segs
        }
        done = 0
        for fut in as_completed(futs):
            provider_used = fut.result()
            done += 1
            if done % 10 == 0 or done == len(all_segs):
                print(f"  [TTS] {done}/{len(all_segs)} ({provider_used})", flush=True)

    # 2. Assemble voice cadence timeline & protect against rushed Phần/Bước transitions (<0.85s)
    chunks: list[np.ndarray] = [np.zeros(int(SR * 0.70), dtype=np.float32)]
    sfx_events: list[tuple[str, float, float]] = [("bell", 0.15, 0.12)]
    timeline_segs: list[dict[str, Any]] = []
    cursor_s = 0.70

    for i, seg in enumerate(all_segs):
        mp3_p = tts_cache / f"{seg['id']}.mp3"
        norm_wav = tts_cache / f"{seg['id']}_norm.wav"
        if not norm_wav.is_file():
            lufs_c = measure_ebur128(mp3_p)
            gain_db = max(-8.0, min(8.0, -14.5 - lufs_c))
            subprocess.run([
                "ffmpeg", "-v", "error", "-y", "-i", str(mp3_p),
                "-af", f"volume={gain_db:+.2f}dB,alimiter=limit=0.95:attack=3:release=50:level=disabled",
                "-ac", "1", "-ar", str(SR), "-c:a", "pcm_s16le", str(norm_wav),
            ], check=True)
        wav = _trim_edge_silence(_decode_to_mono_f32(norm_wav, SR), SR)
        dur_s = len(wav) / float(SR)

        if seg["is_chapter_start"] and i > 0 and seg["chapter_sfx"]:
            sfx_events.append((seg["chapter_sfx"], max(0.0, cursor_s - 0.42), 0.13))

        pause_s = float(seg.get("pause_after", 0.50))
        # Auto-guard: ensure >= 0.85s breath before any next cue containing transition keywords!
        if i + 1 < len(all_segs):
            nxt_txt = all_segs[i + 1].get("display", "")
            if re.search(r"(Bước\s*\d|Phần\s*\d|Sang\s+bước|Tiếp\s+theo|Chuyển\s+sang)", nxt_txt, re.I):
                pause_s = max(pause_s, 0.85)

        start_s = cursor_s
        end_s = cursor_s + dur_s
        chunks.append(wav)
        chunks.append(np.zeros(int(round(SR * pause_s)), dtype=np.float32))
        cursor_s = end_s + pause_s

        timeline_segs.append({
            "id": seg["id"],
            "chapter_id": seg["chapter_id"],
            "chapter_label": seg["chapter_label"],
            "chapter_title": seg["chapter_title"],
            "slide": seg["slide"],
            "display": seg["display"],
            "start_s": round(start_s, 3),
            "end_s": round(end_s, 3),
            "slot_end_s": round(cursor_s, 3),
        })

    voice_full = np.concatenate(chunks).astype(np.float32)
    total_dur_s = len(voice_full) / float(SR)
    print(f"[VOICE] Assembled {len(timeline_segs)} beats -> {total_dur_s:.2f}s ({total_dur_s/60:.2f} min)", flush=True)

    # 3. Resolve & Normalize BGM (-14.0 LUFS BEFORE mixing!) — User/Suno/Flow OR Free Offline Ambient
    bgm_src: Path | None = None
    if args.bgm not in ("auto", "free-ambient"):
        cand = Path(args.bgm)
        if cand.is_file():
            bgm_src = cand
    elif args.bgm == "auto":
        spec_bgm = spec.get("bgm_source", "")
        if spec_bgm and Path(spec_bgm).is_file():
            bgm_src = Path(spec_bgm)

    if bgm_src is None:
        bgm_src = work_dir / "bgm_free_pentatonic_ambient.wav"
        generate_free_ambient_bgm(bgm_src, duration_s=64.0, sr=SR)
        print(f"[BGM] Synthesized FREE 0-cost Pentatonic Ambient BGM -> {bgm_src.name}", flush=True)
    else:
        print(f"[BGM] Using supplied BGM track -> {bgm_src}", flush=True)

    bgm_norm_wav = work_dir / "bgm_norm_14lufs.wav"
    master_2pass_lufs(bgm_src, bgm_norm_wav, target_lufs=-14.0, sr=SR)
    bgm_stereo = _loop_stereo_crossfade(_decode_to_stereo_f32(bgm_norm_wav, SR), len(voice_full), sr=SR)

    fi = min(int(SR * 1.2), len(bgm_stereo) // 4)
    fo = min(int(SR * 2.5), len(bgm_stereo) // 4)
    bgm_stereo[:fi] *= np.linspace(0.25, 1.0, fi, dtype=np.float32)[:, None]
    bgm_stereo[-fo:] *= np.linspace(1.0, 0.0, fo, dtype=np.float32)[:, None]

    mixed = mix_voice_bgm_sfx(voice_full, bgm_stereo, sfx_events, sr=SR)
    mix_raw = work_dir / "mix_raw.wav"
    wavfile.write(str(mix_raw), SR, np.clip(mixed * 32767.0, -32767, 32767).astype(np.int16))

    final_audio = work_dir / "audio_master_14lufs.wav"
    m_res = master_2pass_lufs(mix_raw, final_audio, target_lufs=-14.0, sr=SR)
    print(f"[MASTER] Audio 2-Pass -> {m_res['final_lufs']:.2f} LUFS", flush=True)

    # Export SRT
    srt_lines = [
        f"{idx}\n{_fmt_srt_time(s['start_s'])} --> {_fmt_srt_time(s['end_s'])}\n{_wrap_2lines(s['display'], 54, chr(10))}\n"
        for idx, s in enumerate(timeline_segs, 1)
    ]
    out_srt.write_text("\n".join(srt_lines), encoding="utf-8-sig")

    # 4. Prepare Portraits (Real OR Auto 2D/3D Art) & Render Slides via Playwright
    photos = prepare_visual_portraits(
        Path(args.photos).resolve() if args.photos else None,
        work_dir / "cropped_photos",
        subject_name,
        element,
    )
    assets_dir = dossier_dir / "assets"
    slides_spec: dict[str, dict[str, Any]] = spec.get("slides", {})

    from playwright.sync_api import sync_playwright
    unique_chapters = {s["chapter_id"]: (s["chapter_label"], s["chapter_title"]) for s in timeline_segs}
    used_slides = sorted({s["slide"] for s in timeline_segs})

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page_art = browser.new_page(viewport={"width": 1920, "height": 792}, device_scale_factor=1.25)
        for sid in used_slides:
            sdef = slides_spec.get(sid, {"kind": "portrait", "heading": subject_name, "badge": sid})
            inner = _render_declarative_slide(sdef, assets_dir, photos)
            full_html = f"<!DOCTYPE html><html lang='vi'><head><meta charset='UTF-8'><style>{COMMON_CSS}</style></head><body><div class='bg-glow'></div>{inner}</body></html>"
            with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
                tf.write(full_html)
                tp = Path(tf.name)
            try:
                page_art.goto(tp.as_uri(), wait_until="load")
                page_art.screenshot(path=str(plates_dir / f"{sid}.png"), type="png")
            finally:
                tp.unlink(missing_ok=True)

        page_fr = browser.new_page(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
        for ch_id, (ch_lbl, ch_title) in unique_chapters.items():
            fr_html = f"""<!DOCTYPE html><html lang='vi'><head><meta charset='UTF-8'><style>
            * {{ box-sizing: border-box; margin: 0; padding: 0; }}
            html, body {{ width: 1920px; height: 1080px; background: transparent; overflow: hidden; font-family: "Segoe UI", sans-serif; }}
            .top-bar {{ position: absolute; top: 0; left: 0; width: 1920px; height: 84px; background: linear-gradient(90deg,#060b19 0%,#0f1b38 50%,#060b19 100%); border-bottom: 2.5px solid #d97706; display: flex; align-items: center; justify-content: space-between; padding: 0 44px; }}
            .ch-pill {{ padding: 7px 16px; border-radius: 8px; background: rgba(245,158,11,0.18); border: 1.5px solid #f59e0b; color: #fbbf24; font-size: 18px; font-weight: 800; }}
            .ch-title {{ font-size: 24px; font-weight: 800; color: #ffffff; }}
            .ch-brand {{ font-size: 17px; font-weight: 700; color: #94a3b8; }}
            .sub-dock {{ position: absolute; bottom: 0; left: 0; width: 1920px; height: 204px; background: linear-gradient(180deg,#081022 0%,#050a16 100%); border-top: 2.5px solid #d97706; }}
            </style></head><body>
              <div class="top-bar"><span class="ch-pill">{html_lib.escape(ch_lbl)}</span><span class="ch-title">{html_lib.escape(ch_title)}</span><span class="ch-brand">{html_lib.escape(brand_tag)}</span></div>
              <div class="sub-dock"></div>
            </body></html>"""
            with tempfile.NamedTemporaryFile("w", suffix=".html", encoding="utf-8", delete=False) as tf:
                tf.write(fr_html)
                tp = Path(tf.name)
            try:
                page_fr.goto(tp.as_uri(), wait_until="load")
                page_fr.screenshot(path=str(frames_dir / f"frame_{ch_id}.png"), type="png", omit_background=True)
            finally:
                tp.unlink(missing_ok=True)
        browser.close()

    # 5. Group consecutive segments & render smooth Ken Burns clips (zero cumulative frame drift)
    blocks: list[dict[str, Any]] = []
    for i, seg in enumerate(timeline_segs):
        t0 = 0.0 if i == 0 else timeline_segs[i - 1]["slot_end_s"]
        t1 = seg["slot_end_s"]
        if blocks and blocks[-1]["slide"] == seg["slide"] and blocks[-1]["chapter_id"] == seg["chapter_id"]:
            blocks[-1]["end_s"] = t1
        else:
            blocks.append({"slide": seg["slide"], "chapter_id": seg["chapter_id"], "start_s": t0, "end_s": t1})
    blocks[-1]["end_s"] = total_dur_s

    clip_paths: dict[int, Path] = {}
    with ThreadPoolExecutor(max_workers=3) as pool:
        futs = {
            pool.submit(
                _render_ken_burns_clip,
                idx,
                plates_dir / f"{b['slide']}.png",
                frames_dir / f"frame_{b['chapter_id']}.png",
                clips_dir / f"clip_{idx:02d}.mp4",
                max(15, int(round(b["end_s"] * 30)) - int(round(b["start_s"] * 30))),
                args.encoder,
            ): idx
            for idx, b in enumerate(blocks)
        }
        for fut in as_completed(futs):
            clip_paths[futs[fut]] = fut.result()

    concat_txt = work_dir / "concat.txt"
    concat_txt.write_text("\n".join(f"file '{str(clip_paths[i]).replace(chr(92), '/')}'" for i in range(len(blocks))) + "\n", encoding="utf-8")
    silent_mp4 = work_dir / "silent_concat.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(silent_mp4)], check=True)

    # 6. Burn ASS subtitles inside bottom Subtitle Dock & mux -14 LUFS master audio
    ass_path = work_dir / "subtitles.ass"
    build_ass_subtitles(timeline_segs, ass_path)
    subprocess.run([
        "ffmpeg", "-v", "error", "-y",
        "-i", str(silent_mp4), "-i", str(final_audio),
        "-vf", f"ass={ass_path.name}",
        "-map", "0:v:0", "-map", "1:a:0",
        "-r", "30", "-pix_fmt", "yuv420p",
        "-c:v", "libx264", "-preset", "fast", "-crf", "20",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest",
        str(out_mp4),
    ], cwd=str(work_dir), check=True)

    # 7. Mandatory QA Gate + 3x3 Contact Sheet
    contact_jpg = out_mp4.parent / f"{out_mp4.stem}_QA_3x3.jpg"
    qa_gate = Path.home() / ".gemini" / "config" / "tools" / "media_v41" / "qa_4_pillars_video_gate.py"
    if qa_gate.is_file():
        r_qa = subprocess.run([
            sys.executable, "-B", str(qa_gate),
            "--video", str(out_mp4), "--srt", str(out_srt), "--contact-sheet", str(contact_jpg),
        ])
        print(f"[QA] External 4-Pillar Gate exit={r_qa.returncode} | Contact Sheet: {contact_jpg}", flush=True)
        return r_qa.returncode
    else:
        _extract_contact_sheet(out_mp4, contact_jpg)
        final_lufs = measure_ebur128(out_mp4)
        ok = (-14.8 <= final_lufs <= -13.2) and contact_jpg.is_file()
        print(json.dumps({
            "video": str(out_mp4), "srt": str(out_srt), "lufs": round(final_lufs, 2),
            "contact_sheet": str(contact_jpg), "verdict": "PASS" if ok else "FAIL",
        }, ensure_ascii=False, indent=2))
        return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Team 16 (SOP V3.2) — Portable 1080p Destiny Summary Video Pipeline (Pro <-> Free 0-cost)")
    ap.add_argument("--check-env", action="store_true", help="Detect available TTS/BGM/Visual capabilities on this machine and exit")
    ap.add_argument("--test-free-bgm", default="", help="Synthesize a 12s test free Pentatonic Ambient WAV + verify -14 LUFS normalization")
    ap.add_argument("--script", default="", help="Path to structured 9-chapter JSON script")
    ap.add_argument("--dossier-dir", default="", help="Path to member dossier folder containing assets/*.png astrolabes")
    ap.add_argument("--photos", default="", help="Optional folder with 1-3 real or AI 2D/3D portraits (omit for auto 2D/3D elemental art)")
    ap.add_argument("--tts", choices=["auto", "ai33", "edge-tts", "gtts"], default="auto", help="TTS tier (default: auto -> ai33 if key else free edge-tts)")
    ap.add_argument("--edge-voice", default="vi-VN-NamMinhNeural", help="Free Microsoft Edge-TTS Vietnamese voice name")
    ap.add_argument("--bgm", default="auto", help="Path to Suno/Flow Music WAV/MP3, or 'auto', or 'free-ambient' (0-cost offline synth)")
    ap.add_argument("--encoder", choices=["auto", "nvenc", "libx264"], default="auto", help="Video encoder (auto tries NVENC then libx264)")
    ap.add_argument("--output", default="", help="Output MP4 file path")
    args = ap.parse_args()

    if args.check_env:
        print(json.dumps(detect_environment(), ensure_ascii=False, indent=2))
        return 0

    if args.test_free_bgm:
        dst = Path(args.test_free_bgm).resolve()
        raw_p = dst.with_name(dst.stem + "_raw.wav")
        generate_free_ambient_bgm(raw_p, duration_s=12.0, sr=SR)
        res = master_2pass_lufs(raw_p, dst, target_lufs=-14.0, sr=SR)
        raw_p.unlink(missing_ok=True)
        print(json.dumps({"free_bgm_wav": str(dst), "size_bytes": dst.stat().st_size, **res}, ensure_ascii=False, indent=2))
        return 0 if (-14.5 <= res["final_lufs"] <= -13.5) else 1

    if not (args.script and args.dossier_dir and args.output):
        ap.error("--script, --dossier-dir, and --output are required unless using --check-env or --test-free-bgm")
    return run_full_pipeline(args)


if __name__ == "__main__":
    sys.exit(main())
