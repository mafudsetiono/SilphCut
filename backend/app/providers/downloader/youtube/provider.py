import yt_dlp
import uuid
import logging
from typing import Optional, Any, Dict

from ....contracts.providers import DownloaderContract
from ....core.exceptions import ProviderError, ValidationError
from ....domain.models import Video
from ....domain.value_objects import Duration, Resolution, FrameRate
from ....domain.assets import Asset, VideoAsset
from ....pipeline.context import PipelineContext
from ....storage.manager import AssetManager
from ....storage.providers import LocalStorageProvider
from ....storage.registry import InMemoryAssetRegistry

logger = logging.getLogger(__name__)

class YouTubeProvider(DownloaderContract):
    def __init__(self, asset_manager: Optional[AssetManager] = None):
        self.asset_manager = asset_manager or AssetManager(LocalStorageProvider("storage"), InMemoryAssetRegistry())

    def initialize(self) -> None:
        pass

    def validate(self) -> bool:
        return True

    def health_check(self) -> bool:
        return True

    def shutdown(self) -> None:
        pass

    def ingest(self, url: str) -> Video:
        """Standalone convenience method for smoke testing outside pipeline."""
        job_id = str(uuid.uuid4())
        
        asset = self.asset_manager.create_video_asset(
            owner_job=job_id,
            owner_step="INGEST",
            creator_provider="YOUTUBE_PROVIDER",
            extension="mp4"
        )
        
        # We pass a dummy context for the contract signature
        from ....pipeline.context import PipelineContext, PipelineJob
        job = PipelineJob(id=job_id)
        context = PipelineContext(job=job)
        
        return self.download_video(url, asset, context)

    def download_video(self, url: str, asset: Asset, context: PipelineContext) -> Video:
        if not url or "youtube.com" not in url and "youtu.be" not in url:
            raise ValidationError(f"Invalid YouTube URL: {url}")
            
        output_path = asset.local_path()
        
        ydl_opts = {
            'format': 'best[ext=mp4]/best',
            'outtmpl': output_path,
            'quiet': True,
            'no_warnings': True,
        }

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                
                if not info:
                    raise ProviderError("Failed to extract video information.")

                video_id = info.get('id', '')
                title = info.get('title', 'Unknown Title')
                description = info.get('description', '')
                duration_sec = info.get('duration', 0)
                upload_date = info.get('upload_date', '')
                channel = info.get('uploader', '')
                channel_id = info.get('channel_id', '')
                thumbnail = info.get('thumbnail', '')
                view_count = info.get('view_count', 0)
                language = info.get('language', 'en')
                
                fps = info.get('fps', 30.0)
                if not fps:
                    fps = 30.0
                    
                width = info.get('width', 1920)
                height = info.get('height', 1080)
                if not width or not height:
                    width, height = 1920, 1080

                # Formats and Subtitles
                formats = [f.get('format_id') for f in info.get('formats', [])]
                subtitles = list(info.get('subtitles', {}).keys())

                metadata = {
                    "description": description,
                    "upload_date": upload_date,
                    "channel_name": channel,
                    "channel_id": channel_id,
                    "view_count": view_count,
                    "language": language,
                    "available_formats": formats,
                    "subtitles_available": subtitles
                }

                provider_info = {
                    "provider": "yt-dlp",
                    "extractor": info.get('extractor', 'youtube')
                }

                # Create Domain Object
                video = Video(
                    id=video_id,
                    title=title,
                    url=url,
                    asset=asset,
                    duration=Duration(total_ms=int(duration_sec * 1000)),
                    resolution=Resolution(width=width, height=height),
                    fps=FrameRate(fps=float(fps)),
                    thumbnail_url=thumbnail,
                    metadata=metadata,
                    provider_info=provider_info
                )
                
                # Update Asset Metadata
                asset.immutable_metadata["youtube_id"] = video_id
                # Note: real implementation would update asset size and hash via manager.save() 
                # but yt-dlp saves directly to disk. We can trigger an update:
                # To be completely compliant with AssetManager, we just need to let the pipeline know 
                # it was saved, but we can't easily intercept yt-dlp's write. 
                # For now, we assume yt-dlp writes to asset.local_path() correctly.
                
                return video
                
        except yt_dlp.utils.DownloadError as e:
            error_msg = str(e).lower()
            if "private video" in error_msg:
                raise ProviderError(f"Video is private: {url}")
            elif "removed" in error_msg or "video unavailable" in error_msg:
                raise ProviderError(f"Video was removed or is unavailable: {url}")
            elif "age-restricted" in error_msg:
                raise ProviderError(f"Video is age-restricted: {url}")
            elif "geo-restricted" in error_msg or "country" in error_msg:
                raise ProviderError(f"Video is geo-restricted: {url}")
            elif "valid url" in error_msg:
                raise ValidationError(f"Invalid URL provided: {url}")
            else:
                raise ProviderError(f"Download failed: {str(e)}")
        except Exception as e:
            raise ProviderError(f"Unexpected error during download: {str(e)}")
