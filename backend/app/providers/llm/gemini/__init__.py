from typing import List
from ....contracts.providers import LLMProvider
from ....domain.models import Transcript, Clip

class GeminiProvider(LLMProvider):
    def analyze_transcript(self, transcript: Transcript) -> List[Clip]:
        return []
