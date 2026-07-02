from typing import List
from ..pipeline.engine import PipelineEngine
from ..pipeline.context import PipelineResult
from ..pipeline.steps import PipelineStep
from ..storage.manager import AssetManager

class VideoProcessingService:
    def __init__(self, asset_manager: AssetManager):
        self.asset_manager = asset_manager
        self.engine = PipelineEngine(asset_manager)

    async def process_video(self, url: str) -> PipelineResult:
        steps: List[PipelineStep] = []
        return await self.engine.run_pipeline(steps=steps)
