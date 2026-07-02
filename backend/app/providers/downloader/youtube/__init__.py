from ....contracts.providers import DownloaderProvider
from ....domain.models import Video
from ....domain.value_objects import FilePath, Duration, Resolution

class YouTubeProvider(DownloaderProvider):
    def download_video(self, url: str, output_path: FilePath) -> Video:
        return Video(
            id="yt-123",
            title="Sample YouTube Video",
            url=url,
            file=output_path,
            duration=Duration(total_ms=1000),
            resolution=Resolution(width=1920, height=1080)
        )
