from enum import Enum

class PipelineStatus(str, Enum):
    PENDING = "PENDING"
    RUNNING = "RUNNING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"

class JobStatus(str, Enum):
    QUEUED = "QUEUED"
    PROCESSING = "PROCESSING"
    DONE = "DONE"
    ERROR = "ERROR"

class ClipType(str, Enum):
    SHORT = "SHORT"
    HIGHLIGHT = "HIGHLIGHT"
    TEASER = "TEASER"

class ProviderType(str, Enum):
    DOWNLOADER = "DOWNLOADER"
    TRANSCRIBER = "TRANSCRIBER"
    LLM = "LLM"
    SUBTITLE = "SUBTITLE"

class SubtitleFormat(str, Enum):
    SRT = "SRT"
    VTT = "VTT"
    ASS = "ASS"

class ExportFormat(str, Enum):
    MP4 = "MP4"
    MKV = "MKV"
    MOV = "MOV"

class VideoOrientation(str, Enum):
    PORTRAIT = "PORTRAIT"
    LANDSCAPE = "LANDSCAPE"
    SQUARE = "SQUARE"

class ExecutionMode(str, Enum):
    SYNC = "SYNC"
    ASYNC = "ASYNC"
    BATCH = "BATCH"

class ErrorSeverity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"
