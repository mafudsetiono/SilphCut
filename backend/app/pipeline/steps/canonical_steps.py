from . import PipelineStep
from ..context import PipelineContext
from ...storage.manager import AssetManager
from ...contracts.providers import DownloaderContract

class DownloadVideoStep(PipelineStep):
    def __init__(self, provider: DownloaderContract):
        self.provider = provider
        
    @property
    def name(self) -> str:
        return "URL_TO_VIDEO"
        
    async def validate_input(self, context: PipelineContext) -> bool:
        return "url" in context.runtime_variables
        
    async def before_execute(self, context: PipelineContext) -> None:
        pass
        
    async def execute(self, context: PipelineContext, asset_manager: AssetManager) -> None:
        url = context.runtime_variables["url"]
        
        asset = asset_manager.create_video_asset(
            owner_job=context.job.id,
            owner_step=self.name,
            creator_provider="YOUTUBE_DL",
            extension="mp4"
        )
        
        out_path = asset.local_path()
        context.video = self.provider.download_video(url, out_path, context)
        
    async def after_execute(self, context: PipelineContext) -> None:
        pass
        
    async def validate_output(self, context: PipelineContext) -> bool:
        return context.video is not None
        
    async def rollback(self, context: PipelineContext) -> None:
        pass
        
    async def cleanup(self, context: PipelineContext) -> None:
        pass
