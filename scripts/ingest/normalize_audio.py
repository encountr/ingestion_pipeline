"""
Audio Normalization Script

Normalizes raw audio files to standard format (WAV/16kHz/mono/PCM) and tracks
processing in a CSV report.

Usage:
    python3 normalize_audio.py \
      --in-path <input_file> \
      --out-path <output_file> \
      --dataset <DATASET> \
      --session <SESSION_ID> \
      --speaker <SPEAKER_ID>

The script:
1. Checks DATASETS.md exists (gating)
2. Converts audio using FFmpeg
3. Computes audio metrics
4. Writes to normalization report CSV
"""
from pathlib import Path
import argparse
# Import soundfile before pandas to avoid segfault issues
from utils_audio import (
    ffmpeg_normalize_to_wav_16k_mono_pcm,
    compute_wav_metrics,
)

from gate import ensure_datasets_md_gate

def project_root() -> Path:
    """Get the project root directory (2 levels up from this script)."""
    return Path(__file__).resolve().parents[2]

def report_path() -> Path:
    """Get the path to the normalization report CSV."""
    return project_root() / "data" / "v1" / "reports" / "normalization_report.csv"

def upsert_report_row(row: dict) -> None:
    """
    Add or update a row in the normalization report CSV.
    
    If a row with the same output_path exists, it's replaced. Otherwise,
    a new row is appended.
    
    Args:
        row: Dictionary with normalization metadata (dataset, session_id,
             speaker_id, input_path, output_path, metrics, status, etc.)
    
    Note: pandas is imported here (not at top) to avoid segfault when
    importing before soundfile.
    """
    # Import pandas here to avoid segfault when importing before soundfile
    import pandas as pd
    
    rp = report_path()
    rp.parent.mkdir(parents=True, exist_ok=True)

    if rp.exists():
        df = pd.read_csv(rp)
        if "output_path" in df.columns:
            df = df[df["output_path"] != row["output_path"]]
        df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    else:
        df = pd.DataFrame([row])

    df.to_csv(rp, index=False)

def main():
    """
    Main entry point for audio normalization.
    
    Processes command-line arguments, normalizes audio file, computes metrics,
    and updates the normalization report.
    """
    parser = argparse.ArgumentParser(description="Normalize audio to WAV 16kHz mono PCM")
    parser.add_argument("--in-path", required=True, help="Input raw audio file")
    parser.add_argument("--out-path", required=True, help="Output normalized WAV file")
    parser.add_argument("--dataset", required=True, help="Dataset name (AMI, ICSI, etc)")
    parser.add_argument("--session", required=True, help="Session ID")
    parser.add_argument("--speaker", required=True, help="Speaker ID")

    args = parser.parse_args()

    root = project_root()
    ensure_datasets_md_gate(root, dataset_name=args.dataset)

    in_path = Path(args.in_path)
    out_path = Path(args.out_path)

    row = {
        "dataset": args.dataset,
        "session_id": args.session,
        "speaker_id": args.speaker,
        "input_path": str(in_path),
        "output_path": str(out_path),
        "duration_sec": None,
        "sample_rate": None,
        "rms": None,
        "peak": None,
        "clipping_ratio": None,
        "status": "started",
        "error_message": "",
    }

    try:
        ffmpeg_normalize_to_wav_16k_mono_pcm(in_path, out_path)
        metrics = compute_wav_metrics(out_path)

        if metrics["duration_sec"] <= 0:
            raise RuntimeError("Duration <= 0 after normalization")

        row.update(metrics)
        row["status"] = "ok"

        print(
            f"OK {out_path}  "
            f"duration={metrics['duration_sec']:.2f}s  "
            f"clip={metrics['clipping_ratio']:.4f}"
        )

    except Exception as e:
        row["status"] = "error"
        row["error_message"] = str(e)
        raise
    finally:
        upsert_report_row(row)

if __name__ == "__main__":
    main()
