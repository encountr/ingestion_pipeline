# 👋 Start Here - For New Engineers

Welcome! This document will help you get started with the ingestion pipeline.

## What Is This?

This is a **data ingestion pipeline** that standardizes audio datasets for machine learning model training. It converts raw audio files into a normalized format and creates structured manifests.

## Quick Navigation

| Document | Purpose | When to Read |
|----------|---------|--------------|
| **[README.md](README.md)** | Overview and quick start | First thing |
| **[PIPELINE_GUIDE.md](PIPELINE_GUIDE.md)** | How to use the pipeline | When you need to run it |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | How it works internally | When you need to understand design |
| **[DATA_STRUCTURE.md](DATA_STRUCTURE.md)** | File organization | When you need to find files |
| **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** | Common commands | For quick lookups |

## I Want To...

### ...Understand What This Does
→ Read [README.md](README.md) (5 min)

### ...Run the Pipeline
→ Read [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md) (15 min)

### ...Load Data for Model Training
→ Jump to "Reading the Manifest for Model Training" in [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md)

### ...Understand the Architecture
→ Read [ARCHITECTURE.md](ARCHITECTURE.md) (10 min)

### ...Find a File or Understand Structure
→ Read [DATA_STRUCTURE.md](DATA_STRUCTURE.md) (5 min)

### ...Run a Quick Command
→ Check [QUICK_REFERENCE.md](QUICK_REFERENCE.md)

## Pipeline at a Glance

```
Raw Audio → Normalize → Build Manifest → Validate → Ready for Training
```

**Input**: Raw audio files (any format)  
**Output**: 
- Normalized audio (WAV/16kHz/mono/PCM)
- Session manifest (JSONL format)

**Key File**: `data/v1/manifests/sessions.jsonl` - This is what you read for model training!

## Essential Commands

```bash
# Setup
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Normalize audio
cd scripts/ingest
python3 normalize_audio.py --in-path <input> --out-path <output> \
  --dataset AMI --session ES2002a --speaker mix

# Build manifest
python3 build_manifest.py build-ami-session

# Validate
python3 validate_manifest.py validate
```

## Loading Data for Training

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

# Load audio (always 16kHz mono)
session = sessions[0]
audio, sr = sf.read(session['audio']['mix'])
```

See [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md) for complete examples.

## Key Points

✅ All audio is normalized to **WAV/16kHz/mono/PCM** - no format checking needed  
✅ Read manifests from `data/v1/manifests/sessions.jsonl`  
✅ All paths are **relative to project root**  
✅ Train/val/test splits are **deterministic** (hash-based)  
✅ Version tracking ensures **reproducibility**

## Troubleshooting

**Problem**: Segfault when running scripts  
**Solution**: Use `python3` (not `python`), ensure venv is activated

**Problem**: Missing files error  
**Solution**: Run `validate_manifest.py` to check file existence

**Problem**: Import errors  
**Solution**: Check that `DATASETS.md` exists with required headings

See [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md) for more troubleshooting.

## Next Steps

1. **Read [README.md](README.md)** - Get the big picture
2. **Try the quick start** - Process one file to see it work
3. **Read [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md)** - Learn how to use it
4. **Start training** - Use the manifest to load data

## Questions?

- Check [QUICK_REFERENCE.md](QUICK_REFERENCE.md) for common commands
- See [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md) for detailed usage
- Review [ARCHITECTURE.md](ARCHITECTURE.md) for design details

---

**Ready to start?** → Go to [README.md](README.md) or [PIPELINE_GUIDE.md](PIPELINE_GUIDE.md)
