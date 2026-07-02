import pytest
from app.providers.speech.whisper.provider import WhisperSpeechProvider
from app.core.exceptions import ProviderError

def test_missing_audio():
    provider = WhisperSpeechProvider()
    class DummyAsset:
        def local_path(self): return "does_not_exist.wav"
    class DummyAudio:
        asset = DummyAsset()
    class DummyMediaBundle:
        extracted_audio = DummyAudio()
    
    with pytest.raises(ProviderError, match="Audio file not found"):
        provider.transcribe(DummyMediaBundle(), None)
