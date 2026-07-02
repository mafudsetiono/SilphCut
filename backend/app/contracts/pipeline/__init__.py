from abc import ABC, abstractmethod
from ...domain.models import PipelineJob

class PipelineObserverContract(ABC):
    @abstractmethod
    def on_progress(self, job: PipelineJob) -> None:
        pass
