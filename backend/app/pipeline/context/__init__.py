from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime
from ...domain.models import Video, Audio, Analysis, Clip, Subtitle, TranscriptBundle
from ...domain.assets import Asset, Statistics
from ...domain.enums import PipelineStatus

class PipelineJob(BaseModel):
    id: str
    status: PipelineStatus = PipelineStatus.PENDING
    current_step: Optional[str] = None
    progress: float = 0.0
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    execution_time_ms: int = 0
    failure_reason: Optional[str] = None
    warnings: List[str] = Field(default_factory=list)
    metrics: Dict[str, Any] = Field(default_factory=dict)

class PipelineContext(BaseModel):
    job: PipelineJob
    current_asset: Optional[Asset] = None
    video: Optional[Video] = None
    audio: Optional[Audio] = None
    transcript: Optional['TranscriptBundle'] = None
    analysis: Optional[Analysis] = None
    candidate_clips: List[Clip] = Field(default_factory=list)
    selected_clip: Optional[Clip] = None
    subtitle: Optional[Subtitle] = None
    shared_metadata: Dict[str, Any] = Field(default_factory=dict)
    runtime_variables: Dict[str, Any] = Field(default_factory=dict)
    configuration: Dict[str, Any] = Field(default_factory=dict)
    statistics: Statistics = Field(default_factory=Statistics)
    logger: Any = None
    temporary_assets: List[Asset] = Field(default_factory=list)
    execution_metadata: Dict[str, Any] = Field(default_factory=dict)
    
    model_config = ConfigDict(arbitrary_types_allowed=True)

class PipelineResult(BaseModel):
    success: bool
    failure: bool = False
    warning: bool = False
    duration_ms: int = 0
    statistics: Statistics
    generated_assets: List[Asset] = Field(default_factory=list)
    logs: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
    output_objects: Dict[str, Any] = Field(default_factory=dict)
