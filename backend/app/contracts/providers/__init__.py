from abc import ABC, abstractmethod
from typing import List
from ...domain.models import Video, Audio, Transcript, Analysis, Clip, Subtitle
from ...domain.value_objects import FilePath
from ...pipeline.context import PipelineContext

class BaseProviderContract(ABC):
    @abstractmethod
    def initialize(self) -> None:
        pass
        
    @abstractmethod
    def validate(self) -> bool:
        pass
        
    @abstractmethod
    def health_check(self) -> bool:
        pass
        
    @abstractmethod
    def shutdown(self) -> None:
        pass

class DownloaderContract(BaseProviderContract):
    @abstractmethod
    def download_video(self, url: str, output_path: FilePath, context: PipelineContext) -> Video:
        pass

class AudioExtractorContract(BaseProviderContract):
    @abstractmethod
    def extract_audio(self, video: Video, output_path: FilePath, context: PipelineContext) -> Audio:
        pass

class TranscriberContract(BaseProviderContract):
    @abstractmethod
    def transcribe(self, audio: Audio, context: PipelineContext) -> Transcript:
        pass

class LLMAnalyzerContract(BaseProviderContract):
    @abstractmethod
    def analyze(self, transcript: Transcript, context: PipelineContext) -> Analysis:
        pass

class ClipSelectorContract(BaseProviderContract):
    @abstractmethod
    def select_clips(self, analysis: Analysis, video: Video, context: PipelineContext) -> List[Clip]:
        pass

class SubtitleGeneratorContract(BaseProviderContract):
    @abstractmethod
    def generate_subtitles(self, clip: Clip, context: PipelineContext) -> Subtitle:
        pass

class VideoExporterContract(BaseProviderContract):
    @abstractmethod
    def export_video(self, clip: Clip, subtitle: Subtitle, context: PipelineContext) -> FilePath:
        pass
