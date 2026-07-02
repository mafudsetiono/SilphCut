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
    thumbnail_url: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    provider_info: Dict[str, Any] = Field(default_factory=dict)

class Audio(BaseModel):
    asset: Asset
    duration: Duration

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
    transcript: 'TranscriptBundle'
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



class MediaInfo(BaseModel):
    width: int
    height: int
    fps: float
    duration: float
    codec: str
    bitrate: str
    aspect_ratio: str
    audio_codec: str
    color_space: Optional[str] = None

class ProcessingMetrics(BaseModel):
    info_extraction_time: float
    audio_extraction_time: float
    silence_detection_time: float
    waveform_generation_time: float
    thumbnail_generation_time: float
    keyframe_extraction_time: float
    total_processing_time: float

class SilenceInterval(BaseModel):
    start: float
    end: float
    duration: float

class KeyFrame(BaseModel):
    timestamp: float
    frame_number: int
    asset: Asset
    quality_score: Optional[float] = None

class MediaBundle(BaseModel):
    source_video: Video
    extracted_audio: Audio
    keyframes: List[KeyFrame]
    waveform_image: Asset
    waveform_data: Asset
    thumbnail: Asset
    media_information: MediaInfo
    silence_intervals: List[SilenceInterval]
    processing_metrics: ProcessingMetrics

class Word(BaseModel):
    text: str
    start: float
    end: float
    confidence: float

class TranscriptSegment(BaseModel):
    id: str
    text: str
    start: float
    end: float
    duration: float
    average_confidence: float
    words: List[Word]
    speaker: Optional[str] = None

class SpeechStatistics(BaseModel):
    total_words: int
    total_segments: int
    speaking_duration: float
    silence_duration: float
    speech_rate: float
    detected_language: str

class SpeechProcessingMetrics(BaseModel):
    transcription_time: float
    model_name: str
    model_version: str
    device: str
    memory_usage: float
    execution_time: float

class TranscriptBundle(BaseModel):
    asset: Asset
    full_text: str
    segments: List[TranscriptSegment]
    statistics: SpeechStatistics
    metrics: SpeechProcessingMetrics
