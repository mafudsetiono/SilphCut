from ....contracts.providers import TranscriberProvider
from ....domain.models import Audio, Transcript
from ....domain.value_objects import FilePath

class WhisperProvider(TranscriberProvider):
    def transcribe(self, audio: Audio, output_path: FilePath) -> Transcript:
        return Transcript(text="Sample transcript", segments=[])
