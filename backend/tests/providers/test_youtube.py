import pytest
from app.providers.downloader.youtube.provider import YouTubeProvider
from app.core.exceptions import ProviderError, ValidationError
import os

def test_invalid_url():
    provider = YouTubeProvider()
    with pytest.raises(ValidationError, match="Invalid YouTube URL"):
        provider.ingest("https://vimeo.com/123456")

def test_missing_video():
    provider = YouTubeProvider()
    with pytest.raises(ProviderError):
        # Using a dummy ID that definitely doesn't exist
        provider.ingest("https://www.youtube.com/watch?v=doesnotexist12345")
