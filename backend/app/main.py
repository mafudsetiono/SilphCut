from fastapi import FastAPI
from .api import router
from .core.logging import get_logger

logger = get_logger("silphcut.main")

app = FastAPI(title="SilphCut API", description="Local AI Video to Shorts Pipeline")

app.include_router(router, prefix="/api/v1")

@app.on_event("startup")
async def startup_event():
    logger.info("SilphCut API starting up...")

@app.get("/health")
def health_check():
    return {"status": "healthy"}
