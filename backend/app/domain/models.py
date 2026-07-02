from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from .value_objects import (
    Timestamp, Duration, Resolution, FrameRate, Language, 
    ConfidenceScore, ClipScore, AspectRatio, FilePath
)
from .assets import Asset

class Video(BaseModel):
    id: str
    title: str
    url: Optional[str] = None
    asset: Asset
    duration: Duration
    resolution: Resolution
    fps: FrameRate

class Audio(BaseModel):
    asset: Asset
    duration: Duration

class TranscriptSegment(BaseModel):
    text: str
    timestamp: Timestamp
    confidence: ConfidenceScore
    speaker: Optional[str] = None

class Transcript(BaseModel):
    full_text: str
    segments: List[TranscriptSegment]

class Analysis(BaseModel):
    hook_score: ConfidenceScore
    emotion: str
    curiosity: ConfidenceScore
    keywords: List[str]
    summary: str
    reasoning: str
    topic_classification: str

class Clip(BaseModel):
    id: str
    source_video_id: str
    transcript: Transcript
    score: ClipScore
    selection_reason: str
    generated_assets: List[Asset] = Field(default_factory=list)

class Subtitle(BaseModel):
    asset: Asset
    language: Language

class ExportResult(BaseModel):
    job_id: str
    final_clip_asset: Asset
    subtitle_asset: Optional[Asset] = None
