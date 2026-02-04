"""
Manifest Builder Script

Scans normalized audio directories and builds JSONL manifest files that serve
as the single source of truth for downstream feature extraction and model training.

Usage:
    python3 build_manifest.py build-ami-session

The script:
1. Scans normalized_audio/{dataset}/ for session directories
2. Creates manifest entries with audio paths, metadata, and splits
3. Appends to sessions.jsonl (one JSON object per line)
"""
from __future__ import annotations
from pathlib import Path
import json
import typer
import soundfile as sf

from gate import ensure_datasets_md_gate
from schema import SessionManifest, SessionAudio

app = typer.Typer(add_completion=False)

def _project_root() -> Path:
    """Get the project root directory (2 levels up from this script)."""
    return Path(__file__).resolve().parents[2]

def _manifest_path() -> Path:
    """Get the path to the sessions manifest JSONL file."""
    return _project_root() / "data" / "v1" / "manifests" / "sessions.jsonl"

def get_duration(wav_path: Path) -> float:
    """
    Get audio duration in seconds from a WAV file.
    
    Args:
        wav_path: Path to WAV file
        
    Returns:
        Duration in seconds as float
    """
    with sf.SoundFile(wav_path) as f:
        return float(len(f) / f.samplerate)

def assign_split(session_id: str) -> str:
    """
    Assign deterministic train/val/test split based on session_id hash.
    
    Distribution:
    - 80% train (hash % 100 < 80)
    - 10% val (80 <= hash % 100 < 90)
    - 10% test (hash % 100 >= 90)
    
    Note: Uses Python's built-in hash() which is deterministic within
    a single Python process but may vary across machines/Python versions.
    For cross-machine determinism, replace with SHA1 hashing.
    
    Args:
        session_id: Unique session identifier
        
    Returns:
        "train", "val", or "test"
    """
    # deterministic split by hash (stable within one python version/process)
    # If you need cross-machine determinism, replace with sha1 hashing.
    h = abs(hash(session_id)) % 100
    if h < 80:
        return "train"
    if h < 90:
        return "val"
    return "test"

@app.command()
def build_ami_session(
    normalized_root: Path = Path("data/v1/processed/normalized_audio/ami"),
    license_tag: str = "cc-by",
    dataset_version: str = "unknown",
    normalization_version: str = "norm_v1",
):
    """
    Build manifest entries for AMI dataset sessions.
    
    Scans the normalized audio directory for AMI sessions and creates/updates
    manifest entries in sessions.jsonl. Each session directory should contain:
    - mix.wav (optional): Mixed audio from all speakers
    - S*.wav: Individual speaker audio files
    
    Args:
        normalized_root: Path to normalized audio directory (relative to project root)
        license_tag: License identifier (default: "cc-by")
        dataset_version: Dataset version string (default: "unknown")
        normalization_version: Normalization pipeline version (default: "norm_v1")
    
    The function:
    1. Checks DATASETS.md exists (gating)
    2. Scans for session directories
    3. Creates manifest entries with relative paths
    4. Appends to sessions.jsonl (does not overwrite existing entries)
    """
    root = _project_root()
    ensure_datasets_md_gate(root, dataset_name="AMI")

    out_jsonl = _manifest_path()
    out_jsonl.parent.mkdir(parents=True, exist_ok=True)

    norm_root_abs = (root / normalized_root).resolve() if not normalized_root.is_absolute() else normalized_root
    if not norm_root_abs.exists():
        raise FileNotFoundError(f"Normalized root not found: {norm_root_abs}")

    sessions = sorted([p for p in norm_root_abs.iterdir() if p.is_dir()])
    with out_jsonl.open("a", encoding="utf-8") as f:
        for sess_dir in sessions:
            session_native = sess_dir.name  # e.g. ES2002a
            session_id = f"ami_{session_native}"

            mix = sess_dir / "mix.wav"
            speaker_files = sorted(sess_dir.glob("S*.wav"))
            speakers = [p.stem for p in speaker_files]

            audio = SessionAudio(
                mix=str(mix.relative_to(root).as_posix()) if mix.exists() else None,
                speakers={s: str((sess_dir / f"{s}.wav").relative_to(root).as_posix()) for s in speakers},
            )

            dur = get_duration(mix) if mix.exists() else max(get_duration(p) for p in speaker_files)

            m = SessionManifest(
                session_id=session_id,
                dataset="AMI",
                speakers=speakers,
                audio=audio,
                transcripts=None,
                duration_sec=dur,
                split=assign_split(session_id),
                license=license_tag,
                dataset_version=dataset_version,
                normalization_version=normalization_version,
            )
            f.write(m.model_dump_json() + "\n")
            typer.echo(f"Wrote {session_id}")

if __name__ == "__main__":
    build_ami_session()

