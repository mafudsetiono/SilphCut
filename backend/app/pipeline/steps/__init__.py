from abc import ABC, abstractmethod
from ...storage.manager import AssetManager
from ..context import PipelineContext

class PipelineStep(ABC):
    """Base abstraction for all pipeline steps with mandatory async lifecycle."""
    
    @property
    @abstractmethod
    def name(self) -> str:
        pass
    
    @abstractmethod
    async def validate_input(self, context: PipelineContext) -> bool:
        pass
        
    @abstractmethod
    async def before_execute(self, context: PipelineContext) -> None:
        pass
        
    @abstractmethod
    async def execute(self, context: PipelineContext, asset_manager: AssetManager) -> None:
        pass
        
    @abstractmethod
    async def after_execute(self, context: PipelineContext) -> None:
        pass
        
    @abstractmethod
    async def validate_output(self, context: PipelineContext) -> bool:
        pass
        
    @abstractmethod
    async def rollback(self, context: PipelineContext) -> None:
        pass
        
    @abstractmethod
    async def cleanup(self, context: PipelineContext) -> None:
        pass
