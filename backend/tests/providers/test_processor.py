import pytest
from app.providers.processor.ffmpeg.provider import FFmpegMediaProcessorProvider
from app.core.exceptions import ProviderError
import os
import tempfile

def test_missing_video():
    provider = FFmpegMediaProcessorProvider()
    class DummyAsset:
        def local_path(self):
            return "does_not_exist_at_all.mp4"
    class DummyVideo:
        asset = DummyAsset()
    
    with pytest.raises(ProviderError, match="Source video file not found"):
        provider.process_media(DummyVideo(), None)
