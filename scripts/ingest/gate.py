from __future__ import annotations
from pathlib import Path

REQUIRED_HEADINGS = ["## AMI", "## ICSI", "## IEMOCAP", "## CREMA-D"]

def ensure_datasets_md_gate(project_root: Path, dataset_name: str | None = None) -> None:
    """Hard gate: refuses to run if DATASETS.md missing or missing required headings.
    Optionally checks for a specific dataset heading.
    """
    md = project_root / "DATASETS.md"
    if not md.exists():
        raise RuntimeError("DATASETS.md is missing. Fill it out before running ingestion.")

    text = md.read_text(encoding="utf-8")
    for h in REQUIRED_HEADINGS:
        if h not in text:
            raise RuntimeError(f"DATASETS.md is missing required heading: {h}")

    if dataset_name:
        key = f"## {dataset_name.strip().upper()}"
        # AMI / ICSI / IEMOCAP are already uppercase; CREMA-D heading uses dash in doc
        if dataset_name.strip().upper() == "CREMA-D":
            key = "## CREMA-D"
        if key not in text:
            raise RuntimeError(f"DATASETS.md does not include heading for dataset: {key}")
