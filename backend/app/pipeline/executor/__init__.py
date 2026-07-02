from typing import List
from ..steps import PipelineStep
from ..context import PipelineContext, PipelineResult
from ...storage.manager import AssetManager
from ...domain.enums import PipelineStatus
import time

class PipelineExecutor:
    def __init__(self, asset_manager: AssetManager):
        self.asset_manager = asset_manager

    async def execute_steps(self, steps: List[PipelineStep], context: PipelineContext) -> PipelineResult:
        context.job.status = PipelineStatus.RUNNING
        
        for index, step in enumerate(steps):
            context.job.current_step = step.name
            context.job.progress = (index / max(len(steps), 1)) * 100
            
            is_valid = await step.validate_input(context)
            if not is_valid:
                context.job.status = PipelineStatus.FAILED
                context.job.failure_reason = f"Input validation failed at step {step.name}"
                return self._create_result(context, success=False)
            
            try:
                await step.before_execute(context)
                
                start_time = time.time()
                await step.execute(context, self.asset_manager)
                execution_time = int((time.time() - start_time) * 1000)
                context.job.execution_time_ms += execution_time
                
                await step.after_execute(context)
                
                out_valid = await step.validate_output(context)
                if not out_valid:
                    await step.rollback(context)
                    context.job.status = PipelineStatus.FAILED
                    context.job.failure_reason = f"Output validation failed at step {step.name}"
                    return self._create_result(context, success=False)
                    
            except Exception as e:
                await step.rollback(context)
                context.job.status = PipelineStatus.FAILED
                context.job.failure_reason = f"Exception in step {step.name}: {str(e)}"
                return self._create_result(context, success=False)
            finally:
                await step.cleanup(context)
                
        context.job.status = PipelineStatus.COMPLETED
        context.job.progress = 100.0
        return self._create_result(context, success=True)
        
    def _create_result(self, context: PipelineContext, success: bool) -> PipelineResult:
        return PipelineResult(
            success=success,
            failure=not success,
            duration_ms=context.job.execution_time_ms,
            statistics=context.statistics,
            errors=[context.job.failure_reason] if context.job.failure_reason else []
        )
