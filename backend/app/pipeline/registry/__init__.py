from typing import Dict, Type
from ..steps import PipelineStep

class PipelineRegistry:
    def __init__(self):
        self._step_factories: Dict[str, Type[PipelineStep]] = {}

    def register(self, name: str, step_class: Type[PipelineStep]):
        if name in self._step_factories:
            raise ValueError(f"Step {name} already registered")
        self._step_factories[name] = step_class

    def get_step(self, name: str) -> PipelineStep:
        if name not in self._step_factories:
            raise ValueError(f"Step {name} not found in registry")
        return self._step_factories[name]()

registry = PipelineRegistry()
