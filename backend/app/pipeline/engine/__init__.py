from typing import List
from datetime import datetime
import uuid
from ..executor import PipelineExecutor
from ..context import PipelineContext, PipelineResult, PipelineJob
from ..steps import PipelineStep
from ...storage.manager import AssetManager

class PipelineEngine:
    def __init__(self, asset_manager: AssetManager):
        self.asset_manager = asset_manager
        self.executor = PipelineExecutor(asset_manager)

    async def run_pipeline(self, steps: List[PipelineStep]) -> PipelineResult:
        job = PipelineJob(
            id=str(uuid.uuid4()),
            started_at=datetime.utcnow()
        )
        context = PipelineContext(job=job)
        
        result = await self.executor.execute_steps(steps, context)
        job.finished_at = datetime.utcnow()
        return result
