# Pre-Commit Checklist

## Documentation ✅
- [x] README.md updated with overview and quick start
- [x] ARCHITECTURE.md created with pipeline design
- [x] PIPELINE_GUIDE.md created with usage instructions
- [x] DATA_STRUCTURE.md created with file organization
- [x] QUICK_REFERENCE.md created for quick lookups
- [x] Code docstrings added to key functions

## Code Quality ✅
- [x] Import order fixed (soundfile before pandas)
- [x] Lazy pandas import to avoid segfaults
- [x] Error handling in place
- [x] Path handling uses relative paths

## Data Organization ✅
- [x] Raw audio in `data/v1/raw/` (gitignored)
- [x] Normalized audio in `data/v1/processed/normalized_audio/`
- [x] Manifests in `data/v1/manifests/sessions.jsonl`
- [x] Reports in `data/v1/reports/normalization_report.csv`

## Testing ✅
- [x] Normalization script tested and working
- [x] Manifest builder tested and working
- [x] Manifest validator tested and working
- [x] Example session (ES2002a) processed successfully

## For Next Engineer ✅
- [x] Clear documentation on how to use pipeline
- [x] Examples of loading data for model training
- [x] Troubleshooting guide included
- [x] Architecture explained
- [x] Data structure documented

## Files Ready for Commit

### Documentation Files
- `README.md` - Main entry point
- `ARCHITECTURE.md` - Pipeline design
- `PIPELINE_GUIDE.md` - Usage guide
- `DATA_STRUCTURE.md` - File organization
- `QUICK_REFERENCE.md` - Quick commands
- `COMMIT_CHECKLIST.md` - This file

### Code Files
- `scripts/ingest/normalize_audio.py` - Audio normalization
- `scripts/ingest/build_manifest.py` - Manifest builder
- `scripts/ingest/validate_manifest.py` - Manifest validator
- `scripts/ingest/schema.py` - Data models
- `scripts/ingest/gate.py` - Gating system
- `scripts/ingest/utils_audio.py` - Audio utilities

### Configuration Files
- `requirements.txt` - Python dependencies
- `.gitignore` - Git ignore rules
- `DATASETS.md` - Dataset documentation template

### Data Files (Example)
- `data/v1/manifests/sessions.jsonl` - Example manifest entries
- `data/v1/reports/normalization_report.csv` - Example report

## Notes for Committing

1. **Do NOT commit**:
   - `data/v1/raw/` - Raw audio files (too large, gitignored)
   - `.venv/` - Virtual environment
   - `__pycache__/` - Python cache

2. **DO commit**:
   - All documentation files
   - All code files
   - Manifest files (sessions.jsonl)
   - Report files (normalization_report.csv)
   - Example normalized audio (if not too large)

3. **Before committing**:
   - Review all documentation for clarity
   - Ensure examples are correct
   - Verify paths are relative
   - Check that DATASETS.md template is included

## Commit Message Suggestion

```
docs: Add comprehensive pipeline documentation and organize data structure

- Add ARCHITECTURE.md explaining pipeline design and components
- Add PIPELINE_GUIDE.md with detailed usage instructions for engineers
- Add DATA_STRUCTURE.md documenting file organization
- Add QUICK_REFERENCE.md for common commands
- Update README.md with improved overview and quick start
- Add docstrings to key functions in normalize_audio.py and build_manifest.py
- Fix import order to prevent pandas/soundfile segfault issues
- Organize data structure for clarity

This commit prepares the pipeline for handoff to the feature extraction
team with comprehensive documentation on how to use the pipeline and
load data for model training.
```
