from pydantic import BaseModel, Field

class Timestamp(BaseModel):
    start_ms: int = Field(..., ge=0)
    end_ms: int = Field(..., ge=0)

class Duration(BaseModel):
    total_ms: int = Field(..., ge=0)

class ConfidenceScore(BaseModel):
    score: float = Field(..., ge=0.0, le=1.0)

class ClipScore(BaseModel):
    score: float = Field(..., ge=0.0, le=100.0)

class Progress(BaseModel):
    percent: float = Field(..., ge=0.0, le=100.0)

class FilePath(BaseModel):
    path: str

class DirectoryPath(BaseModel):
    path: str

class MimeType(BaseModel):
    type: str

class Language(BaseModel):
    code: str

class ModelVersion(BaseModel):
    version: str

class PromptVersion(BaseModel):
    version: str

class ProviderName(BaseModel):
    name: str

class Resolution(BaseModel):
    width: int = Field(..., gt=0)
    height: int = Field(..., gt=0)

class AspectRatio(BaseModel):
    ratio: str

class FrameRate(BaseModel):
    fps: float = Field(..., gt=0)

class SampleRate(BaseModel):
    hz: int = Field(..., gt=0)

class VideoCodec(BaseModel):
    codec: str

class AudioCodec(BaseModel):
    codec: str
