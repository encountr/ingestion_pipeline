# Pipeline Architecture

## Overview

This ingestion pipeline standardizes audio datasets for machine learning model training. It transforms raw audio files into a normalized format and creates structured manifests that serve as the single source of truth for downstream feature extraction and model training.

## Pipeline Flow

```
Raw Audio Files
    ↓
[1] Download & Organize
    ↓
[2] Normalize Audio (WAV/16kHz/mono/PCM)
    ↓
[3] Build Session Manifests (JSONL)
    ↓
[4] Validate Manifests
    ↓
Normalized Audio + Manifests → Feature Extraction Pipeline → Model Training
```

## Components

### 1. Gate System (`scripts/ingest/gate.py`)
- **Purpose**: Ensures legal/compliance documentation exists before processing
- **Function**: Checks for `DATASETS.md` with required dataset headings
- **Why**: Prevents accidental processing of datasets without proper licensing documentation

### 2. Audio Normalization (`scripts/ingest/normalize_audio.py`)
- **Purpose**: Converts audio to standard format
- **Output Format**: WAV, 16kHz sample rate, mono channel, PCM 16-bit
- **Process**:
  1. Uses FFmpeg to convert audio format
  2. Computes audio metrics (duration, RMS, peak, clipping ratio)
  3. Writes normalization report to CSV
- **Input**: Raw audio files in any format
- **Output**: Standardized WAV files in `data/v1/processed/normalized_audio/`

### 3. Manifest Builder (`scripts/ingest/build_manifest.py`)
- **Purpose**: Creates structured session manifests
- **Format**: JSONL (one JSON object per line)
- **Content**: Session metadata, audio paths, speaker info, splits, provenance
- **Output**: `data/v1/manifests/sessions.jsonl`
- **Key Features**:
  - Deterministic train/val/test splits (hash-based)
  - Relative paths for portability
  - Version tracking for reproducibility

### 4. Manifest Validator (`scripts/ingest/validate_manifest.py`)
- **Purpose**: Ensures manifest integrity
- **Checks**:
  - File existence
  - Schema validation
  - Duration > 0
  - Required fields present

### 5. Data Schema (`scripts/ingest/schema.py`)
- **Purpose**: Defines manifest structure using Pydantic
- **Key Models**:
  - `SessionManifest`: Main session record
  - `SessionAudio`: Audio file paths (mix + individual speakers)
  - `SessionTranscripts`: Transcript paths (optional)

## Data Structure

```
data/
├── v1/
│   ├── raw/                    # Raw audio files (gitignored)
│   │   └── {dataset}/
│   │       └── {session_id}/
│   │           └── *.wav
│   │
│   ├── processed/
│   │   └── normalized_audio/   # Standardized audio (WAV/16kHz/mono/PCM)
│   │       └── {dataset}/
│   │           └── {session_id}/
│   │               ├── mix.wav      # Mixed audio from all speakers
│   │               ├── S0.wav       # Speaker 0 individual track
│   │               ├── S1.wav       # Speaker 1 individual track
│   │               └── ...
│   │
│   ├── manifests/
│   │   └── sessions.jsonl       # Single source of truth (JSONL format)
│   │
│   └── reports/
│       └── normalization_report.csv  # Normalization tracking
│
└── _dowloads/                   # Download scripts and temporary files
    └── {dataset}/
        └── {dataset}_download.sh
```

## Manifest Schema

Each line in `sessions.jsonl` is a JSON object with:

```json
{
  "session_id": "ami_ES2002a",           // Unique identifier: {dataset}_{native_id}
  "dataset": "AMI",                       // Dataset name
  "speakers": ["S0", "S1", "S2", "S3"],  // List of speaker IDs
  "audio": {
    "mix": "data/v1/processed/normalized_audio/ami/ES2002a/mix.wav",
    "speakers": {
      "S0": "data/v1/processed/normalized_audio/ami/ES2002a/S0.wav",
      "S1": "data/v1/processed/normalized_audio/ami/ES2002a/S1.wav"
    }
  },
  "transcripts": null,                   // Optional transcript paths
  "duration_sec": 1272.64,              // Audio duration in seconds
  "split": "train",                      // train/val/test (deterministic)
  "license": "cc-by",                    // License tag
  "dataset_version": "unknown",          // Dataset version tracking
  "normalization_version": "norm_v1",    // Normalization pipeline version
  "manifest_schema_version": "v1"         // Schema version
}
```

## Key Design Decisions

1. **Normalized Format**: All audio standardized to WAV/16kHz/mono/PCM for consistency
2. **JSONL Manifests**: One session per line, easy to stream/process
3. **Relative Paths**: All paths relative to project root for portability
4. **Deterministic Splits**: Hash-based split assignment ensures reproducibility
5. **Version Tracking**: Tracks dataset, normalization, and schema versions
6. **Gate System**: Prevents processing without proper documentation

## Integration with Feature Pipeline

The feature extraction pipeline should:
1. **Read only** from `data/v1/manifests/sessions.jsonl`
2. Use paths in manifest to load normalized audio files
3. Trust the manifest schema - no need to re-validate audio format
4. Use `split` field for train/val/test separation

## Reproducibility

- All paths are relative to project root
- Normalization version tracked in manifest
- Dataset version tracked in manifest
- Schema version ensures compatibility
- Deterministic splits based on session_id hash
