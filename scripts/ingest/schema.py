from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Literal

Split = Literal["train", "val", "test"]

class SessionAudio(BaseModel):
    mix: Optional[str] = None
    speakers: Dict[str, str] = Field(default_factory=dict)  # e.g. {"S1": "path.wav"}

class SessionTranscripts(BaseModel):
    words: Optional[str] = None
    segments: Optional[str] = None

class SessionManifest(BaseModel):
    session_id: str
    dataset: str
    speakers: List[str]
    audio: SessionAudio
    transcripts: Optional[SessionTranscripts] = None
    duration_sec: float
    split: Split
    license: str

    # provenance / reproducibility
    dataset_version: Optional[str] = None
    normalization_version: Optional[str] = None
    manifest_schema_version: str = "v1"
