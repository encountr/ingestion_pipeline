# Data Ingestion Pipeline Template (v1)

> **👋 New here?** Start with [START_HERE.md](START_HERE.md) for a quick orientation!

This repository contains a production-ready pipeline for ingesting and standardizing audio datasets for machine learning model training.

## Overview

The pipeline transforms raw audio files into a standardized format and creates structured manifests that serve as the single source of truth for downstream feature extraction and model training.

**Key Features:**
- ✅ Normalizes audio to **WAV / 16kHz / mono / PCM** format
- ✅ Builds **JSONL session manifests** as single source of truth
- ✅ Validates manifests for data integrity
- ✅ Tracks processing with detailed reports
- ✅ Ensures legal compliance with gating system

## Documentation

- **[ARCHITECTURE.md](ARCHITECTURE.md)** - Pipeline architecture and design decisions
- **[PIPELINE_GUIDE.md](PIPELINE_GUIDE.md)** - Detailed usage guide for engineers
- **[DATA_STRUCTURE.md](DATA_STRUCTURE.md)** - Data organization and file structure

## Quick Start

### 1. Setup Environment

```bash
# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install FFmpeg (required)
brew install ffmpeg  # macOS
# OR
sudo apt-get install ffmpeg  # Ubuntu
```

### 2. Document Dataset

Edit `DATASETS.md` and fill in required dataset headings. This file **gates** all ingestion commands.

### 3. Normalize Audio

```bash
cd scripts/ingest

# Normalize a single file
python3 normalize_audio.py \
  --in-path ../../data/v1/raw/ami/ES2002a/ES2002a.Mix-Headset.wav \
  --out-path ../../data/v1/processed/normalized_audio/ami/ES2002a/mix.wav \
  --dataset AMI \
  --session ES2002a \
  --speaker mix
```

### 4. Build Manifest

```bash
python3 build_manifest.py build-ami-session
```

### 5. Validate

```bash
python3 validate_manifest.py validate
```

## Pipeline Workflow

```
Raw Audio Files
    ↓
[1] Normalize Audio (WAV/16kHz/mono/PCM)
    ↓
[2] Build Session Manifests (JSONL)
    ↓
[3] Validate Manifests
    ↓
Normalized Audio + Manifests → Feature Extraction → Model Training
```

## Data Structure

```
data/v1/
├── raw/                    # Raw audio files (gitignored)
├── processed/
│   └── normalized_audio/  # Standardized audio output
├── manifests/
│   └── sessions.jsonl     # Single source of truth
└── reports/
    └── normalization_report.csv
```

See [DATA_STRUCTURE.md](DATA_STRUCTURE.md) for detailed documentation.

## For Model Training Engineers

**Read the manifest:**
```python
import json
from pathlib import Path

# Load sessions
sessions = []
with open('data/v1/manifests/sessions.jsonl', 'r') as f:
    for line in f:
        if line.strip():
            sessions.append(json.loads(line))

# Filter by split
train_sessions = [s for s in sessions if s['split'] == 'train']
```

**Load audio:**
```python
import soundfile as sf

# Audio paths in manifest are relative to project root
audio_path = Path(session['audio']['mix'])
audio, sr = sf.read(audio_path)  # Always 16kHz mono
```

See [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md) for complete examples.

## Key Points

- ✅ All manifest paths are **relative to project root**
- ✅ Feature pipeline should read **only** from `data/v1/manifests/sessions.jsonl`
- ✅ All normalized audio is **WAV/16kHz/mono/PCM** - no format checking needed
- ✅ Train/val/test splits are **deterministic** (hash-based on session_id)
- ✅ Version tracking ensures **reproducibility**

## Troubleshooting

**Import errors / segfaults:**
- Use `python3` (not `python`)
- Ensure virtual environment is activated
- Script imports soundfile before pandas to avoid conflicts

**Missing files:**
- Run validation to check file existence
- Verify paths in manifest are correct
- Ensure running from project root

See [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md) for more troubleshooting tips.

## Order of Work (Recommended)

1. **Fill `DATASETS.md`** - Document license and access info
2. **Set up environment** - Install FFmpeg and Python dependencies
3. **Test with small subset** - Normalize a few files, build manifest, validate
4. **Bulk ingestion** - Process remaining sessions after validation passes
5. **Never change format** - Once normalized format is set, don't change it

## License & Compliance

The `DATASETS.md` file must be filled out before processing any dataset. This ensures proper licensing documentation and compliance tracking.

## Contributing

When adding new datasets:
1. Add dataset heading to `DATASETS.md`
2. Follow existing naming conventions
3. Update documentation if schema changes
4. Test with small subset first
