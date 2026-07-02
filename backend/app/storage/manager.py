from typing import Type, TypeVar
from .providers import StorageProvider
from .registry import AssetRegistry
from .factory import AssetFactory
from .validator import AssetValidator
from .hasher import AssetHasher
from .cleaner import AssetCleaner
from .lifecycle import AssetLifecycleManager
from .operations import AssetMover, AssetCopier
from ..domain.assets import Asset, VideoAsset, AudioAsset, TranscriptAsset, SubtitleAsset, ImageAsset
class DataAsset(Asset):
    pass

T = TypeVar('T', bound=Asset)

class AssetManager:
    """Facade for the entire Asset & Storage Engine."""
    
    def __init__(self, provider: StorageProvider, registry: AssetRegistry):
        self.provider = provider
        self.registry = registry
        self.factory = AssetFactory(provider)
        self.validator = AssetValidator()
        self.hasher = AssetHasher()
        self.cleaner = AssetCleaner(provider)
        self.lifecycle = AssetLifecycleManager(registry, self.cleaner)
        self.mover = AssetMover(provider)
        self.copier = AssetCopier(provider)

    def create_video_asset(self, owner_job: str, owner_step: str, creator_provider: str, extension: str) -> VideoAsset:
        asset = self.factory.create(VideoAsset, "downloads", owner_job, owner_step, creator_provider, extension, "video/mp4")
        self.registry.register(asset)
        return asset

    def create_audio_asset(self, owner_job: str, owner_step: str, creator_provider: str, extension: str) -> AudioAsset:
        asset = self.factory.create(AudioAsset, "audio", owner_job, owner_step, creator_provider, extension, "audio/mpeg")
        self.registry.register(asset)
        return asset

    def create_transcript_asset(self, owner_job: str, owner_step: str, creator_provider: str, extension: str) -> TranscriptAsset:
        asset = self.factory.create(TranscriptAsset, "transcripts", owner_job, owner_step, creator_provider, extension, "application/json")
        self.registry.register(asset)
        return asset

    def create_subtitle_asset(self, owner_job: str, owner_step: str, creator_provider: str, extension: str) -> SubtitleAsset:
        asset = self.factory.create(SubtitleAsset, "subtitles", owner_job, owner_step, creator_provider, extension, "text/plain")
        self.registry.register(asset)
        return asset

    def create_data_asset(self, owner_job: str, owner_step: str, creator_provider: str, extension: str) -> 'DataAsset':
        asset = self.factory.create(DataAsset, "data", owner_job, owner_step, creator_provider, extension, "application/json")
        self.registry.register(asset)
        return asset

    def create_image_asset(self, owner_job: str, owner_step: str, creator_provider: str, extension: str) -> ImageAsset:
        mime = "image/png" if extension == "png" else "image/jpeg"
        asset = self.factory.create(ImageAsset, "thumbnails", owner_job, owner_step, creator_provider, extension, mime)
        self.registry.register(asset)
        return asset

    def save(self, asset: Asset, data: bytes) -> None:
        logical_path = asset.immutable_metadata["logical_path"]
        self.provider.save(logical_path, data)
        asset.size_bytes = len(data)
        
        with self.provider.open_stream(logical_path) as stream:
            asset.checksum = self.hasher.calculate_sha256(stream)
            
        self.registry.update(asset)

    def load(self, asset: Asset) -> Asset:
        return asset

    def rollback_job(self, job_id: str) -> None:
        self.lifecycle.rollback_job(job_id)
