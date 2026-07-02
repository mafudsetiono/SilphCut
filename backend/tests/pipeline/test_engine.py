import pytest
import asyncio
from app.pipeline.engine import PipelineEngine
from app.pipeline.context import PipelineContext
from app.pipeline.steps import PipelineStep
from app.storage.manager import AssetManager
from app.storage.providers import LocalStorageProvider
from app.storage.registry import InMemoryAssetRegistry

class MockSuccessStep(PipelineStep):
    @property
    def name(self) -> str:
        return "mock_success"

    async def validate_input(self, context: PipelineContext) -> bool:
        return True
        
    async def before_execute(self, context: PipelineContext) -> None:
        pass
        
    async def execute(self, context: PipelineContext, asset_manager: AssetManager) -> None:
        context.shared_metadata["mock_success"] = True
        
    async def after_execute(self, context: PipelineContext) -> None:
        pass
        
    async def validate_output(self, context: PipelineContext) -> bool:
        return True
        
    async def rollback(self, context: PipelineContext) -> None:
        pass
        
    async def cleanup(self, context: PipelineContext) -> None:
        pass

class MockFailingStep(PipelineStep):
    @property
    def name(self) -> str:
        return "mock_failing"
        
    async def validate_input(self, context: PipelineContext) -> bool:
        return True
        
    async def before_execute(self, context: PipelineContext) -> None:
        pass
        
    async def execute(self, context: PipelineContext, asset_manager: AssetManager) -> None:
        raise ValueError("Simulated failure")
        
    async def after_execute(self, context: PipelineContext) -> None:
        pass
        
    async def validate_output(self, context: PipelineContext) -> bool:
        return True
        
    async def rollback(self, context: PipelineContext) -> None:
        context.shared_metadata["rolled_back"] = True
        
    async def cleanup(self, context: PipelineContext) -> None:
        context.shared_metadata["cleaned_up"] = True

@pytest.mark.asyncio
async def test_successful_pipeline():
    am = AssetManager(LocalStorageProvider("storage"), InMemoryAssetRegistry())
    engine = PipelineEngine(am)
    steps = [MockSuccessStep()]
    result = await engine.run_pipeline(steps)
    assert result.success is True

@pytest.mark.asyncio
async def test_failing_pipeline():
    am = AssetManager(LocalStorageProvider("storage"), InMemoryAssetRegistry())
    engine = PipelineEngine(am)
    steps = [MockSuccessStep(), MockFailingStep()]
    result = await engine.run_pipeline(steps)
    assert result.success is False
