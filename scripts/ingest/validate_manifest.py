from __future__ import annotations
import json
from pathlib import Path
import typer

from schema import SessionManifest

app = typer.Typer(add_completion=False)

def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]

@app.command()
def validate(jsonl_path: Path = Path("data/v1/manifests/sessions.jsonl")):
    root = _project_root()
    jp = (root / jsonl_path) if not jsonl_path.is_absolute() else jsonl_path
    if not jp.exists():
        raise FileNotFoundError(jp)

    bad = 0
    total = 0
    with jp.open("r", encoding="utf-8") as f:
        for i, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            total += 1
            obj = json.loads(line)
            m = SessionManifest(**obj)

            # existence checks
            if m.audio.mix:
                p = root / m.audio.mix
                if not p.exists():
                    typer.echo(f"[{i}] missing mix: {m.audio.mix}")
                    bad += 1
            for spk, rel in m.audio.speakers.items():
                p = root / rel
                if not p.exists():
                    typer.echo(f"[{i}] missing speaker {spk}: {rel}")
                    bad += 1

            # basic sanity
            if m.duration_sec <= 0:
                typer.echo(f"[{i}] non-positive duration: {m.session_id}")
                bad += 1

    if bad:
        raise RuntimeError(f"Manifest validation failed: {bad} issues across {total} rows")
    typer.echo(f"Manifest OK ({total} sessions)")

if __name__ == "__main__":
    validate()

