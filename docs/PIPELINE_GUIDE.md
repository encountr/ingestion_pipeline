# Pipeline Usage Guide

## For AI Engineers: How to Use This Pipeline

This guide explains how to run the ingestion pipeline and understand its output for feeding data to your model.

## Quick Start

### Prerequisites

1. **Python 3.12+** with virtual environment support
2. **FFmpeg** installed (`brew install ffmpeg` on macOS)
3. **Dataset documentation** filled in `DATASETS.md`

### Setup

```bash
# 1. Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Verify FFmpeg is installed
ffmpeg -version
```

## Pipeline Workflow

### Step 1: Download Raw Audio

Place raw audio files in `data/v1/raw/{dataset}/{session_id}/`

Example structure:
```
data/v1/raw/ami/ES2002a/
├── ES2002a.Mix-Headset.wav
├── ES2002a.Headset-0.wav
├── ES2002a.Headset-1.wav
├── ES2002a.Headset-2.wav
└── ES2002a.Headset-3.wav
```

### Step 2: Normalize Audio Files

Normalize each audio file to standard format:

```bash
cd scripts/ingest

# Normalize mix audio
python3 normalize_audio.py \
  --in-path ../../data/v1/raw/ami/ES2002a/ES2002a.Mix-Headset.wav \
  --out-path ../../data/v1/processed/normalized_audio/ami/ES2002a/mix.wav \
  --dataset AMI \
  --session ES2002a \
  --speaker mix

# Normalize individual speaker tracks
python3 normalize_audio.py \
  --in-path ../../data/v1/raw/ami/ES2002a/ES2002a.Headset-0.wav \
  --out-path ../../data/v1/processed/normalized_audio/ami/ES2002a/S0.wav \
  --dataset AMI \
  --session ES2002a \
  --speaker S0

# Repeat for S1, S2, S3...
```

**What happens:**
- Audio converted to WAV/16kHz/mono/PCM
- Metrics computed (duration, RMS, peak, clipping)
- Report written to `data/v1/reports/normalization_report.csv`

### Step 3: Build Manifest

After normalizing all files for a session:

```bash
python3 build_manifest.py build-ami-session
```

**What happens:**
- Scans `data/v1/processed/normalized_audio/ami/` for sessions
- Creates/updates `data/v1/manifests/sessions.jsonl`
- Assigns deterministic train/val/test splits
- Records all metadata

### Step 4: Validate Manifest

```bash
python3 validate_manifest.py validate
```

**What happens:**
- Checks all files exist
- Validates schema
- Ensures data integrity

## Reading the Manifest for Model Training

### Loading Sessions

```python
import json
from pathlib import Path

def load_sessions(manifest_path: Path):
    """Load all sessions from manifest."""
    sessions = []
    with open(manifest_path, 'r') as f:
        for line in f:
            if line.strip():
                sessions.append(json.loads(line))
    return sessions

# Load all sessions
manifest_path = Path("data/v1/manifests/sessions.jsonl")
sessions = load_sessions(manifest_path)

# Filter by split
train_sessions = [s for s in sessions if s['split'] == 'train']
val_sessions = [s for s in sessions if s['split'] == 'val']
test_sessions = [s for s in sessions if s['split'] == 'test']
```

### Loading Audio Files

```python
import soundfile as sf
import numpy as np
from pathlib import Path

def load_audio(session, audio_type='mix'):
    """
    Load audio from session manifest.
    
    Args:
        session: Session dict from manifest
        audio_type: 'mix' or speaker ID like 'S0', 'S1', etc.
    """
    if audio_type == 'mix':
        audio_path = session['audio']['mix']
    else:
        audio_path = session['audio']['speakers'][audio_type]
    
    # Paths in manifest are relative to project root
    full_path = Path(audio_path)
    audio, sr = sf.read(full_path)
    
    # Verify format (should always be 16kHz mono)
    assert sr == 16000, f"Expected 16kHz, got {sr}Hz"
    assert audio.ndim == 1, f"Expected mono, got {audio.ndim}D"
    
    return audio, sr

# Example: Load mix audio for a session
session = sessions[0]
mix_audio, sample_rate = load_audio(session, 'mix')

# Example: Load individual speaker audio
speaker_audio, sr = load_audio(session, 'S0')
```

### Iterating Over Sessions

```python
from pathlib import Path
import json

def iterate_sessions(manifest_path: Path, split=None):
    """
    Iterate over sessions, optionally filtered by split.
    
    Args:
        manifest_path: Path to sessions.jsonl
        split: Optional filter ('train', 'val', 'test')
    """
    with open(manifest_path, 'r') as f:
        for line in f:
            if not line.strip():
                continue
            session = json.loads(line)
            if split is None or session['split'] == split:
                yield session

# Iterate over training sessions
for session in iterate_sessions(manifest_path, split='train'):
    print(f"Processing {session['session_id']}")
    mix_audio, sr = load_audio(session, 'mix')
    # Your feature extraction / model training code here
```

## Understanding the Output

### Normalized Audio Format

All normalized audio files are:
- **Format**: WAV
- **Sample Rate**: 16,000 Hz
- **Channels**: Mono (1 channel)
- **Bit Depth**: 16-bit PCM
- **Data Type**: Float32 when loaded with soundfile (normalized to [-1, 1])

### Manifest Fields

| Field | Description | Example |
|-------|-------------|---------|
| `session_id` | Unique identifier | `"ami_ES2002a"` |
| `dataset` | Source dataset | `"AMI"` |
| `speakers` | List of speaker IDs | `["S0", "S1", "S2", "S3"]` |
| `audio.mix` | Path to mixed audio | `"data/v1/processed/.../mix.wav"` |
| `audio.speakers` | Dict of speaker audio paths | `{"S0": "path/to/S0.wav", ...}` |
| `duration_sec` | Audio duration | `1272.64` |
| `split` | Train/val/test assignment | `"train"` |
| `license` | License tag | `"cc-by"` |

### Normalization Report

Check `data/v1/reports/normalization_report.csv` for:
- Processing status
- Audio metrics (RMS, peak, clipping ratio)
- Error messages if normalization failed

## Common Workflows

### Adding a New Session

1. Place raw audio in `data/v1/raw/{dataset}/{session_id}/`
2. Normalize each audio file
3. Run `build_manifest.py` to add to manifest
4. Validate with `validate_manifest.py`

### Bulk Processing Multiple Sessions

```bash
# Normalize all files in a directory
for file in data/v1/raw/ami/ES2002a/*.wav; do
    basename=$(basename "$file" .wav)
    python3 normalize_audio.py \
      --in-path "$file" \
      --out-path "../../data/v1/processed/normalized_audio/ami/ES2002a/${basename}.wav" \
      --dataset AMI \
      --session ES2002a \
      --speaker "${basename}"
done

# Build manifest for all sessions
python3 build_manifest.py build-ami-session
```

### Checking Data Quality

```python
import json
from pathlib import Path
import pandas as pd

# Load normalization report
report = pd.read_csv("data/v1/reports/normalization_report.csv")

# Check for errors
errors = report[report['status'] != 'ok']
print(f"Errors: {len(errors)}")
print(errors[['session_id', 'speaker_id', 'error_message']])

# Check audio statistics
print(f"Total duration: {report['duration_sec'].sum() / 3600:.2f} hours")
print(f"Average duration: {report['duration_sec'].mean():.2f} seconds")
print(f"Sample rate: {report['sample_rate'].unique()}")  # Should all be 16000
```

## Troubleshooting

### Import Errors / Segfaults

If you encounter segfaults when importing pandas + soundfile:
- The script has been fixed to import soundfile before pandas
- Make sure you're using `python3` (not `python`)
- Ensure virtual environment is activated

### Missing Files

If validation fails:
- Check that all normalized files exist
- Verify paths in manifest are correct
- Ensure you're running from project root

### FFmpeg Errors

If normalization fails:
- Verify FFmpeg is installed: `ffmpeg -version`
- Check input file format is supported
- Review error messages in normalization report

## Next Steps for Model Training

1. **Load sessions** from `sessions.jsonl`
2. **Filter by split** (train/val/test)
3. **Load audio** using paths in manifest
4. **Extract features** (your feature extraction code)
5. **Train model** using features

The pipeline ensures all audio is in the same format, so you can focus on feature extraction and model training without worrying about format inconsistencies.
