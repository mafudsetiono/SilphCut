from pydantic import BaseModel, Field, PrivateAttr
from typing import Dict, Any, Optional, Callable, BinaryIO
from enum import Enum
from datetime import datetime
from uuid import UUID, uuid4
from .value_objects import MimeType

class AssetLifecycleState(str, Enum):
    TEMPORARY = "TEMPORARY"
    PERSISTENT = "PERSISTENT"
    ARCHIVED = "ARCHIVED"
    DELETED = "DELETED"

class Metadata(BaseModel):
    key: str
    value: Any

class ProcessingMetrics(BaseModel):
    execution_time_ms: int = 0
    cpu_usage_percent: float = 0.0
    ram_usage_mb: float = 0.0
    token_usage: int = 0
    estimated_api_cost: float = 0.0

class Statistics(BaseModel):
    metrics: ProcessingMetrics = Field(default_factory=ProcessingMetrics)

class Asset(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    type: MimeType
    extension: str
    size_bytes: int = 0
    checksum: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    lifecycle_state: AssetLifecycleState = AssetLifecycleState.TEMPORARY
    owner_job: str = ""
    owner_step: str = ""
    creator_provider: str = ""
    immutable_metadata: Dict[str, Any] = Field(default_factory=dict)
    
    _uri: str = PrivateAttr(default="")
    _local_path: str = PrivateAttr(default="")
    _stream_opener: Optional[Callable[[], BinaryIO]] = PrivateAttr(default=None)

    def bind_storage(self, uri: str, local_path: str, stream_opener: Callable[[], BinaryIO]) -> None:
        self._uri = uri
        self._local_path = local_path
        self._stream_opener = stream_opener

    def uri(self) -> str:
        return self._uri

    def local_path(self) -> str:
        return self._local_path

    def open_stream(self) -> BinaryIO:
        if self._stream_opener:
            return self._stream_opener()
        raise RuntimeError("Storage stream opener not bound to this asset.")

class VideoAsset(Asset):
    pass

class ImageAsset(Asset):
    pass

class AudioAsset(Asset):
    pass

class TranscriptAsset(Asset):
    pass

class SubtitleAsset(Asset):
    pass
