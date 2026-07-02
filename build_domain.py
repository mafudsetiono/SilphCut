import os

files = {
    "backend/app/domain/value_objects/__init__.py": """from pydantic import BaseModel
from typing import Optional

class Timestamp(BaseModel):
    start_ms: int
    end_ms: int

class Duration(BaseModel):
    total_ms: int

class FilePath(BaseModel):
    path: str
    exists: bool = False

class Resolution(BaseModel):
    width: int
    height: int

class Language(BaseModel):
    code: str
""",
    "backend/app/domain/models/__init__.py": """from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from ..value_objects import Timestamp, Duration, FilePath, Resolution, Language

class Video(BaseModel):
    id: str
    title: str
    url: Optional[str]
    file: FilePath
    duration: Duration
    resolution: Resolution

class Audio(BaseModel):
    file: FilePath
    duration: Duration

class Transcript(BaseModel):
    text: str
    segments: List[Dict[str, Any]] # simplified for scaffolding

class Clip(BaseModel):
    id: str
    timestamp: Timestamp
    score: float
    reasoning: str

class Subtitle(BaseModel):
    file: FilePath
    language: Language

class PipelineJob(BaseModel):
    id: str
    status: str = "PENDING"
    progress: float = 0.0
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    logs: List[str] = []
    metrics: Dict[str, Any] = {}
    errors: List[str] = []
"""
}

base = r"d:\SilphCut"
for filepath, content in files.items():
    full_path = os.path.join(base, filepath)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
