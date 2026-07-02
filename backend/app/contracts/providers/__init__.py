from abc import ABC, abstractmethod
from typing import List
from ...domain.models import Video, Audio, Analysis, Clip, Subtitle, MediaBundle, TranscriptBundle
from ...domain.value_objects import FilePath
from ...domain.assets import Asset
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
    def download_video(self, url: str, asset: 'Asset', context: 'PipelineContext') -> Video:
        pass

class MediaProcessorContract(BaseProviderContract):
    @abstractmethod
    def process_media(self, video: Video, context: 'PipelineContext') -> MediaBundle:
        pass

class AudioExtractorContract(BaseProviderContract):
    @abstractmethod
    def extract_audio(self, video: Video, output_path: FilePath, context: PipelineContext) -> Audio:
        pass

class SpeechProviderContract(BaseProviderContract):
    @abstractmethod
    def transcribe(self, media: MediaBundle, context: 'PipelineContext') -> TranscriptBundle:
        pass

class LLMAnalyzerContract(BaseProviderContract):
    @abstractmethod
    def analyze(self, transcript: 'TranscriptBundle', context: 'PipelineContext') -> Analysis:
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
