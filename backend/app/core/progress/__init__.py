from pydantic import BaseModel
from typing import Optional

class ProgressUpdate(BaseModel):
    job_id: str
    step_name: str
    percent: float
    message: Optional[str] = None
