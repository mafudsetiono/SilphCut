from fastapi import APIRouter
from pydantic import BaseModel
from ..services import VideoProcessingService
from ..storage.manager import AssetManager
from ..storage.providers import LocalStorageProvider
from ..storage.registry import InMemoryAssetRegistry

router = APIRouter()
asset_manager = AssetManager(LocalStorageProvider("storage"), InMemoryAssetRegistry())
video_service = VideoProcessingService(asset_manager=asset_manager)

class ProcessVideoRequest(BaseModel):
    url: str

@router.post("/process")
async def process_video(request: ProcessVideoRequest):
    result = await video_service.process_video(url=request.url)
    return {"success": result.success, "errors": result.errors}
