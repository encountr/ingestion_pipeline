from __future__ import annotations
import subprocess
from pathlib import Path
import soundfile as sf
import numpy as np

def ffmpeg_normalize_to_wav_16k_mono_pcm(in_path: Path, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-i", str(in_path),
        "-ac", "1",
        "-ar", "16000",
        "-c:a", "pcm_s16le",
        str(out_path),
    ]
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"ffmpeg failed for {in_path}:\n{p.stderr}")

def compute_wav_metrics(wav_path: Path) -> dict:
    audio, sr = sf.read(wav_path)
    if sr != 16000:
        raise ValueError(f"Expected 16kHz audio; got {sr} for {wav_path}")
    if audio.ndim != 1:
        raise ValueError(f"Expected mono audio; got shape {audio.shape} for {wav_path}")

    duration_sec = float(len(audio) / sr) if len(audio) else 0.0
    peak = float(np.max(np.abs(audio))) if len(audio) else 0.0
    rms = float(np.sqrt(np.mean(audio ** 2))) if len(audio) else 0.0

    clip_thresh = 0.999
    clipping_ratio = float(np.mean(np.abs(audio) >= clip_thresh)) if len(audio) else 0.0

    return {
        "duration_sec": duration_sec,
        "sample_rate": int(sr),
        "peak": peak,
        "rms": rms,
        "clipping_ratio": clipping_ratio,
    }
