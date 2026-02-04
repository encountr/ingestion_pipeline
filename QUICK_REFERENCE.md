# Quick Reference Guide

## Common Commands

### Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
brew install ffmpeg  # macOS
```

### Normalize Audio
```bash
cd scripts/ingest
python3 normalize_audio.py \
  --in-path ../../data/v1/raw/{dataset}/{session}/{file}.wav \
  --out-path ../../data/v1/processed/normalized_audio/{dataset}/{session}/{output}.wav \
  --dataset {DATASET} \
  --session {SESSION_ID} \
  --speaker {SPEAKER_ID}
```

### Build Manifest
```bash
cd scripts/ingest
python3 build_manifest.py build-ami-session
```

### Validate Manifest
```bash
cd scripts/ingest
python3 validate_manifest.py validate
```

## File Locations

| Purpose | Location |
|---------|----------|
| Raw audio | `data/v1/raw/{dataset}/{session}/` |
| Normalized audio | `data/v1/processed/normalized_audio/{dataset}/{session}/` |
| Manifest | `data/v1/manifests/sessions.jsonl` |
| Reports | `data/v1/reports/normalization_report.csv` |

## Manifest Schema Quick Reference

```json
{
  "session_id": "ami_ES2002a",
  "dataset": "AMI",
  "speakers": ["S0", "S1", "S2", "S3"],
  "audio": {
    "mix": "data/v1/processed/normalized_audio/ami/ES2002a/mix.wav",
    "speakers": {"S0": "path/to/S0.wav", ...}
  },
  "duration_sec": 1272.64,
  "split": "train",
  "license": "cc-by"
}
```

## Loading Data in Python

```python
import json
from pathlib import Path
import soundfile as sf

# Load manifest
sessions = []
with open('data/v1/manifests/sessions.jsonl', 'r') as f:
    for line in f:
        if line.strip():
            sessions.append(json.loads(line))

# Filter by split
train = [s for s in sessions if s['split'] == 'train']

# Load audio
session = sessions[0]
audio, sr = sf.read(session['audio']['mix'])  # Always 16kHz mono
```

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Segfault on import | Use `python3`, ensure venv activated |
| Missing files | Run `validate_manifest.py` |
| FFmpeg errors | Check `ffmpeg -version`, verify input format |
| Import errors | Check `DATASETS.md` exists with required headings |

## Normalized Audio Specs

- **Format**: WAV
- **Sample Rate**: 16,000 Hz
- **Channels**: Mono (1)
- **Bit Depth**: 16-bit PCM
- **Data Type**: Float32 [-1, 1] when loaded

## Next Steps

1. Read [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md) for detailed usage
2. Check [ARCHITECTURE.md](ARCHITECTURE.md) for design details
3. See [DATA_STRUCTURE.md](DATA_STRUCTURE.md) for file organization
