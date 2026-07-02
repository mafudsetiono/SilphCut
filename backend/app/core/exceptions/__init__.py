class BaseError(Exception):
    """Root exception for all SilphCut errors."""
    pass

class ValidationError(BaseError):
    """Raised when domain validation fails."""
    pass

class PipelineError(BaseError):
    """Raised for orchestration or runtime pipeline issues."""
    pass

class ProviderError(BaseError):
    """Raised when an external provider integration fails."""
    pass

class ConfigurationError(BaseError):
    """Raised for missing or invalid configuration."""
    pass

class StorageError(BaseError):
    """Raised for file system or asset management issues."""
    pass

class ProcessingError(BaseError):
    """Raised during media processing (e.g. FFmpeg failures)."""
    pass

class ExportError(BaseError):
    """Raised when final export rendering fails."""
    pass
