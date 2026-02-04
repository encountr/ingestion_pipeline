# Data Structure Documentation

## Directory Layout

```
ingestion_pipeline_template/
├── data/
│   ├── v1/                          # Version 1 data structure
│   │   ├── raw/                     # Raw audio files (gitignored)
│   │   │   └── {dataset}/
│   │   │       └── {session_id}/
│   │   │           └── *.wav        # Original audio files
│   │   │
│   │   ├── processed/
│   │   │   └── normalized_audio/   # Standardized audio output
│   │   │       └── {dataset}/
│   │   │           └── {session_id}/
│   │   │               ├── mix.wav    # Mixed audio (all speakers)
│   │   │               ├── S0.wav    # Speaker 0 individual track
│   │   │               ├── S1.wav    # Speaker 1 individual track
│   │   │               └── S*.wav    # Additional speakers
│   │   │
│   │   ├── manifests/
│   │   │   └── sessions.jsonl       # Single source of truth manifest
│   │   │
│   │   └── reports/
│   │       └── normalization_report.csv  # Processing tracking
│   │
│   └── _dowloads/                   # Download scripts (not processed)
│       └── {dataset}/
│           ├── {dataset}_download.sh
│           └── ...                  # Temporary download files
│
├── scripts/
│   └── ingest/                      # Ingestion pipeline scripts
│       ├── __init__.py
│       ├── gate.py                  # Dataset gating system
│       ├── normalize_audio.py       # Audio normalization script
│       ├── build_manifest.py        # Manifest builder
│       ├── validate_manifest.py    # Manifest validator
│       ├── schema.py                # Pydantic data models
│       └── utils_audio.py           # Audio utility functions
│
├── DATASETS.md                      # Dataset documentation (required)
├── README.md                         # Main documentation
├── ARCHITECTURE.md                   # Pipeline architecture
├── PIPELINE_GUIDE.md                # Usage guide for engineers
├── DATA_STRUCTURE.md                # This file
├── requirements.txt                 # Python dependencies
└── .gitignore                       # Git ignore rules
```

## File Naming Conventions

### Raw Audio Files
- Format: `{session_id}.{type}.wav`
- Example: `ES2002a.Mix-Headset.wav`, `ES2002a.Headset-0.wav`
- Location: `data/v1/raw/{dataset}/{session_id}/`

### Normalized Audio Files
- Mix: `mix.wav` (always lowercase)
- Speakers: `S0.wav`, `S1.wav`, `S2.wav`, etc. (S prefix + number)
- Location: `data/v1/processed/normalized_audio/{dataset}/{session_id}/`

### Session IDs
- Format: `{dataset}_{native_session_id}`
- Examples:
  - `ami_ES2002a` (AMI dataset, session ES2002a)
  - `icsi_Bdb001` (ICSI dataset, session Bdb001)
  - `iemocap_Ses01F_impro01` (IEMOCAP dataset)

## Data Flow

### Input → Output Mapping

```
Raw Audio (any format)
    ↓
[normalize_audio.py]
    ↓
Normalized Audio (WAV/16kHz/mono/PCM)
    ↓
[build_manifest.py]
    ↓
Manifest Entry (JSONL)
```

### Example: AMI Dataset Session ES2002a

**Input (Raw):**
```
data/v1/raw/ami/ES2002a/
├── ES2002a.Mix-Headset.wav      (39MB, original format)
├── ES2002a.Headset-0.wav        (39MB, original format)
├── ES2002a.Headset-1.wav        (39MB, original format)
├── ES2002a.Headset-2.wav        (39MB, original format)
└── ES2002a.Headset-3.wav        (39MB, original format)
```

**Output (Normalized):**
```
data/v1/processed/normalized_audio/ami/ES2002a/
├── mix.wav      (16kHz mono WAV, ~39MB)
├── S0.wav       (16kHz mono WAV, ~39MB)
├── S1.wav       (16kHz mono WAV, ~39MB)
├── S2.wav       (16kHz mono WAV, ~39MB)
└── S3.wav       (16kHz mono WAV, ~39MB)
```

**Manifest Entry:**
```json
{
  "session_id": "ami_ES2002a",
  "dataset": "AMI",
  "speakers": ["S0", "S1", "S2", "S3"],
  "audio": {
    "mix": "data/v1/processed/normalized_audio/ami/ES2002a/mix.wav",
    "speakers": {
      "S0": "data/v1/processed/normalized_audio/ami/ES2002a/S0.wav",
      "S1": "data/v1/processed/normalized_audio/ami/ES2002a/S1.wav",
      "S2": "data/v1/processed/normalized_audio/ami/ES2002a/S2.wav",
      "S3": "data/v1/processed/normalized_audio/ami/ES2002a/S3.wav"
    }
  },
  "duration_sec": 1272.64,
  "split": "train",
  ...
}
```

## Manifest File Format

### File: `data/v1/manifests/sessions.jsonl`

- **Format**: JSONL (JSON Lines) - one JSON object per line
- **Encoding**: UTF-8
- **Purpose**: Single source of truth for all sessions
- **Usage**: Read by feature extraction pipeline

### Reading the Manifest

```python
import json

# Read all sessions
sessions = []
with open('data/v1/manifests/sessions.jsonl', 'r') as f:
    for line in f:
        if line.strip():
            sessions.append(json.loads(line))

# Each session is a dict with the schema defined in schema.py
```

### Manifest Schema

See `ARCHITECTURE.md` for full schema documentation.

Key fields:
- `session_id`: Unique identifier
- `audio.mix`: Path to mixed audio file
- `audio.speakers`: Dict mapping speaker IDs to file paths
- `split`: train/val/test assignment
- `duration_sec`: Audio duration in seconds

## Normalization Report Format

### File: `data/v1/reports/normalization_report.csv`

CSV file tracking normalization process:

| Column | Description | Example |
|--------|-------------|---------|
| `dataset` | Dataset name | `AMI` |
| `session_id` | Session identifier | `ES2002a` |
| `speaker_id` | Speaker or 'mix' | `mix`, `S0`, `S1` |
| `input_path` | Raw audio path | `data/v1/raw/ami/...` |
| `output_path` | Normalized audio path | `data/v1/processed/...` |
| `duration_sec` | Audio duration | `1272.64` |
| `sample_rate` | Sample rate (should be 16000) | `16000` |
| `rms` | RMS amplitude | `0.0075` |
| `peak` | Peak amplitude | `0.7049` |
| `clipping_ratio` | Clipping ratio | `0.0` |
| `status` | Processing status | `ok`, `error` |
| `error_message` | Error if failed | `""` |

## Path Conventions

### All Paths Are Relative

All paths in manifests and reports are **relative to project root**:
- ✅ `data/v1/processed/normalized_audio/ami/ES2002a/mix.wav`
- ❌ `/absolute/path/to/mix.wav`
- ❌ `../../relative/path/mix.wav`

This ensures:
- Portability across machines
- Easy relocation of project
- Consistent path resolution

### Resolving Paths

```python
from pathlib import Path

# Project root
project_root = Path(__file__).resolve().parents[1]  # Adjust as needed

# Path from manifest
manifest_path = "data/v1/processed/normalized_audio/ami/ES2002a/mix.wav"

# Resolve to absolute path
absolute_path = project_root / manifest_path
```

## Git Ignore Rules

The following are gitignored (see `.gitignore`):
- `data/v1/raw/**` - Raw audio files (too large, user-specific)
- `.venv/` - Virtual environment
- `__pycache__/` - Python cache
- `*.pyc` - Compiled Python files

**Not ignored** (should be committed):
- `data/v1/manifests/` - Manifest files
- `data/v1/reports/` - Normalization reports
- `data/v1/processed/` - Normalized audio (if not too large)
- All scripts and documentation

## Versioning

### Data Version: `v1`

Current data structure version is `v1`. If schema changes:
1. Create new version directory (`v2/`)
2. Update `manifest_schema_version` in schema
3. Maintain backward compatibility where possible

### Normalization Version: `norm_v1`

Current normalization pipeline version. If normalization changes:
1. Update `normalization_version` in build_manifest.py
2. Document changes
3. Re-normalize affected sessions if needed

## Storage Considerations

### Raw Audio
- **Size**: Large (varies by format, typically 30-100MB per session)
- **Location**: `data/v1/raw/` (gitignored)
- **Purpose**: Source files, can be deleted after normalization

### Normalized Audio
- **Size**: ~39MB per session (16kHz mono WAV)
- **Location**: `data/v1/processed/normalized_audio/`
- **Purpose**: Standardized format for model training
- **Retention**: Keep for model training pipeline

### Manifests
- **Size**: Small (~1KB per session)
- **Location**: `data/v1/manifests/`
- **Purpose**: Single source of truth
- **Retention**: Keep permanently

### Reports
- **Size**: Small (~200 bytes per file processed)
- **Location**: `data/v1/reports/`
- **Purpose**: Processing tracking and debugging
- **Retention**: Keep for audit trail
