import os
import shutil

def write_file(filepath: str, content: str):
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content.strip() + "\n")

# 1. Update Domain Assets
domain_assets_content = """from pydantic import BaseModel, Field, PrivateAttr
from typing import Dict, Any, Optional, Callable, BinaryIO
from enum import Enum
from datetime import datetime
from uuid import UUID, uuid4
from .value_objects import MimeType

class AssetLifecycleState(str, Enum):
    TEMPORARY = "TEMPORARY"
    PERSISTENT = "PERSISTENT"
    ARCHIVED = "ARCHIVED"
    DELETED = "DELETED"

class Metadata(BaseModel):
    key: str
    value: Any

class ProcessingMetrics(BaseModel):
    execution_time_ms: int = 0
    cpu_usage_percent: float = 0.0
    ram_usage_mb: float = 0.0
    token_usage: int = 0
    estimated_api_cost: float = 0.0

class Statistics(BaseModel):
    metrics: ProcessingMetrics = Field(default_factory=ProcessingMetrics)

class Asset(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    type: MimeType
    extension: str
    size_bytes: int = 0
    checksum: str = ""
    created_at: datetime = Field(default_factory=datetime.utcnow)
    lifecycle_state: AssetLifecycleState = AssetLifecycleState.TEMPORARY
    owner_job: str = ""
    owner_step: str = ""
    creator_provider: str = ""
    immutable_metadata: Dict[str, Any] = Field(default_factory=dict)
    
    _uri: str = PrivateAttr(default="")
    _local_path: str = PrivateAttr(default="")
    _stream_opener: Optional[Callable[[], BinaryIO]] = PrivateAttr(default=None)

    def bind_storage(self, uri: str, local_path: str, stream_opener: Callable[[], BinaryIO]) -> None:
        self._uri = uri
        self._local_path = local_path
        self._stream_opener = stream_opener

    def uri(self) -> str:
        return self._uri

    def local_path(self) -> str:
        return self._local_path

    def open_stream(self) -> BinaryIO:
        if self._stream_opener:
            return self._stream_opener()
        raise RuntimeError("Storage stream opener not bound to this asset.")

class VideoAsset(Asset):
    pass

class AudioAsset(Asset):
    pass

class TranscriptAsset(Asset):
    pass

class SubtitleAsset(Asset):
    pass
"""
write_file(r"d:\SilphCut\backend\app\domain\assets.py", domain_assets_content)

# 2. Delete old core/asset_manager
old_am = r"d:\SilphCut\backend\app\core\asset_manager"
if os.path.exists(old_am):
    shutil.rmtree(old_am)

# 3. Create storage module files
storage_files = {
    "__init__.py": "",
    "providers.py": """from abc import ABC, abstractmethod
from typing import BinaryIO
from pathlib import Path
import shutil

class StorageProvider(ABC):
    @abstractmethod
    def save(self, path: str, data: bytes) -> None:
        pass
        
    @abstractmethod
    def delete(self, path: str) -> None:
        pass
        
    @abstractmethod
    def exists(self, path: str) -> bool:
        pass
        
    @abstractmethod
    def move(self, src: str, dest: str) -> None:
        pass
        
    @abstractmethod
    def copy(self, src: str, dest: str) -> None:
        pass
        
    @abstractmethod
    def get_uri(self, path: str) -> str:
        pass
        
    @abstractmethod
    def get_local_path(self, path: str) -> str:
        pass
        
    @abstractmethod
    def open_stream(self, path: str, mode: str = "rb") -> BinaryIO:
        pass

class LocalStorageProvider(StorageProvider):
    def __init__(self, base_path: str):
        self.base_path = Path(base_path)
        self.base_path.mkdir(parents=True, exist_ok=True)
        
    def _full_path(self, path: str) -> Path:
        return self.base_path / path

    def save(self, path: str, data: bytes) -> None:
        p = self._full_path(path)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)

    def delete(self, path: str) -> None:
        p = self._full_path(path)
        if p.exists():
            p.unlink()

    def exists(self, path: str) -> bool:
        return self._full_path(path).exists()

    def move(self, src: str, dest: str) -> None:
        s = self._full_path(src)
        d = self._full_path(dest)
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(s), str(d))

    def copy(self, src: str, dest: str) -> None:
        s = self._full_path(src)
        d = self._full_path(dest)
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(str(s), str(d))

    def get_uri(self, path: str) -> str:
        return f"file://{self._full_path(path).absolute()}"

    def get_local_path(self, path: str) -> str:
        return str(self._full_path(path).absolute())

    def open_stream(self, path: str, mode: str = "rb") -> BinaryIO:
        p = self._full_path(path)
        return open(p, mode)
""",
    "registry.py": """from abc import ABC, abstractmethod
from typing import List, Dict, Optional
from uuid import UUID
from ..domain.assets import Asset

class AssetRegistry(ABC):
    @abstractmethod
    def register(self, asset: Asset) -> None:
        pass
        
    @abstractmethod
    def get(self, asset_id: UUID) -> Optional[Asset]:
        pass
        
    @abstractmethod
    def get_all_by_job(self, job_id: str) -> List[Asset]:
        pass
        
    @abstractmethod
    def update(self, asset: Asset) -> None:
        pass

class InMemoryAssetRegistry(AssetRegistry):
    def __init__(self):
        self._assets: Dict[UUID, Asset] = {}

    def register(self, asset: Asset) -> None:
        self._assets[asset.id] = asset

    def get(self, asset_id: UUID) -> Optional[Asset]:
        return self._assets.get(asset_id)

    def get_all_by_job(self, job_id: str) -> List[Asset]:
        return [a for a in self._assets.values() if a.owner_job == job_id]

    def update(self, asset: Asset) -> None:
        self._assets[asset.id] = asset
""",
    "locator.py": """from uuid import UUID

class AssetLocator:
    @staticmethod
    def generate_logical_path(category: str, job_id: str, asset_id: UUID, extension: str) -> str:
        return f"{category}/{job_id}/{asset_id}.{extension}"
""",
    "factory.py": """from typing import Type, TypeVar
from ..domain.assets import Asset, AssetLifecycleState
from ..domain.value_objects import MimeType
from uuid import uuid4
from .providers import StorageProvider
from .locator import AssetLocator

T = TypeVar('T', bound=Asset)

class AssetFactory:
    def __init__(self, provider: StorageProvider):
        self.provider = provider

    def create(self, asset_class: Type[T], category: str, owner_job: str, owner_step: str, creator_provider: str, extension: str, mime_type: str) -> T:
        asset_id = uuid4()
        logical_path = AssetLocator.generate_logical_path(category, owner_job, asset_id, extension)
        
        asset = asset_class(
            id=asset_id,
            type=MimeType(type=mime_type),
            extension=extension,
            lifecycle_state=AssetLifecycleState.TEMPORARY,
            owner_job=owner_job,
            owner_step=owner_step,
            creator_provider=creator_provider
        )
        
        uri = self.provider.get_uri(logical_path)
        local_path = self.provider.get_local_path(logical_path)
        
        asset.bind_storage(
            uri=uri,
            local_path=local_path,
            stream_opener=lambda path=logical_path: self.provider.open_stream(path)
        )
        
        asset.immutable_metadata["logical_path"] = logical_path
        
        return asset
""",
    "validator.py": """from ..domain.assets import Asset

class AssetValidator:
    def validate_size(self, asset: Asset, max_bytes: int) -> bool:
        return asset.size_bytes <= max_bytes
        
    def validate_extension(self, asset: Asset, allowed: list[str]) -> bool:
        return asset.extension in allowed
""",
    "hasher.py": """import hashlib
from typing import BinaryIO

class AssetHasher:
    @staticmethod
    def calculate_sha256(stream: BinaryIO) -> str:
        hasher = hashlib.sha256()
        for chunk in iter(lambda: stream.read(4096), b""):
            hasher.update(chunk)
        stream.seek(0)
        return hasher.hexdigest()
""",
    "cleaner.py": """from .providers import StorageProvider
from ..domain.assets import Asset, AssetLifecycleState
import logging

logger = logging.getLogger(__name__)

class AssetCleaner:
    def __init__(self, provider: StorageProvider):
        self.provider = provider

    def cleanup_temporary_assets(self, assets: list[Asset]) -> None:
        for asset in assets:
            if asset.lifecycle_state == AssetLifecycleState.TEMPORARY:
                logical_path = asset.immutable_metadata.get("logical_path")
                if logical_path and self.provider.exists(logical_path):
                    self.provider.delete(logical_path)
                    asset.lifecycle_state = AssetLifecycleState.DELETED
                    logger.info(f"Cleaned up temporary asset {asset.id}")
""",
    "lifecycle.py": """from .cleaner import AssetCleaner
from .registry import AssetRegistry
from ..domain.assets import AssetLifecycleState

class AssetLifecycleManager:
    def __init__(self, registry: AssetRegistry, cleaner: AssetCleaner):
        self.registry = registry
        self.cleaner = cleaner

    def mark_persistent(self, asset_id) -> None:
        asset = self.registry.get(asset_id)
        if asset:
            asset.lifecycle_state = AssetLifecycleState.PERSISTENT
            self.registry.update(asset)

    def rollback_job(self, job_id: str) -> None:
        assets = self.registry.get_all_by_job(job_id)
        self.cleaner.cleanup_temporary_assets(assets)
""",
    "operations.py": """from .providers import StorageProvider
from ..domain.assets import Asset
from .locator import AssetLocator

class AssetMover:
    def __init__(self, provider: StorageProvider):
        self.provider = provider

    def move_asset(self, asset: Asset, new_category: str) -> None:
        old_path = asset.immutable_metadata["logical_path"]
        new_path = AssetLocator.generate_logical_path(
            new_category, asset.owner_job, asset.id, asset.extension
        )
        self.provider.move(old_path, new_path)
        asset.immutable_metadata["logical_path"] = new_path
        
        asset.bind_storage(
            uri=self.provider.get_uri(new_path),
            local_path=self.provider.get_local_path(new_path),
            stream_opener=lambda path=new_path: self.provider.open_stream(path)
        )

class AssetCopier:
    def __init__(self, provider: StorageProvider):
        self.provider = provider

    def copy_asset(self, asset: Asset, new_category: str) -> str:
        old_path = asset.immutable_metadata["logical_path"]
        new_path = AssetLocator.generate_logical_path(
            new_category, asset.owner_job, asset.id, asset.extension
        )
        self.provider.copy(old_path, new_path)
        return new_path
""",
    "manager.py": """from typing import Type, TypeVar
from .providers import StorageProvider
from .registry import AssetRegistry
from .factory import AssetFactory
from .validator import AssetValidator
from .hasher import AssetHasher
from .cleaner import AssetCleaner
from .lifecycle import AssetLifecycleManager
from .operations import AssetMover, AssetCopier
from ..domain.assets import Asset, VideoAsset, AudioAsset, TranscriptAsset, SubtitleAsset

T = TypeVar('T', bound=Asset)

class AssetManager:
    \"\"\"Facade for the entire Asset & Storage Engine.\"\"\"
    
    def __init__(self, provider: StorageProvider, registry: AssetRegistry):
        self.provider = provider
        self.registry = registry
        self.factory = AssetFactory(provider)
        self.validator = AssetValidator()
        self.hasher = AssetHasher()
        self.cleaner = AssetCleaner(provider)
        self.lifecycle = AssetLifecycleManager(registry, self.cleaner)
        self.mover = AssetMover(provider)
        self.copier = AssetCopier(provider)

    def create_video_asset(self, owner_job: str, owner_step: str, creator_provider: str, extension: str) -> VideoAsset:
        asset = self.factory.create(VideoAsset, "downloads", owner_job, owner_step, creator_provider, extension, "video/mp4")
        self.registry.register(asset)
        return asset

    def create_audio_asset(self, owner_job: str, owner_step: str, creator_provider: str, extension: str) -> AudioAsset:
        asset = self.factory.create(AudioAsset, "audio", owner_job, owner_step, creator_provider, extension, "audio/mpeg")
        self.registry.register(asset)
        return asset

    def create_transcript_asset(self, owner_job: str, owner_step: str, creator_provider: str, extension: str) -> TranscriptAsset:
        asset = self.factory.create(TranscriptAsset, "transcripts", owner_job, owner_step, creator_provider, extension, "application/json")
        self.registry.register(asset)
        return asset

    def create_subtitle_asset(self, owner_job: str, owner_step: str, creator_provider: str, extension: str) -> SubtitleAsset:
        asset = self.factory.create(SubtitleAsset, "subtitles", owner_job, owner_step, creator_provider, extension, "text/plain")
        self.registry.register(asset)
        return asset

    def save(self, asset: Asset, data: bytes) -> None:
        logical_path = asset.immutable_metadata["logical_path"]
        self.provider.save(logical_path, data)
        asset.size_bytes = len(data)
        
        with self.provider.open_stream(logical_path) as stream:
            asset.checksum = self.hasher.calculate_sha256(stream)
            
        self.registry.update(asset)

    def load(self, asset: Asset) -> Asset:
        return asset

    def rollback_job(self, job_id: str) -> None:
        self.lifecycle.rollback_job(job_id)
"""
}

for filename, content in storage_files.items():
    write_file(os.path.join(r"d:\SilphCut\backend\app\storage", filename), content)

# 4. Search and Replace old imports
def replace_in_file(path, old, new):
    if not os.path.exists(path): return
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    if old in content:
        content = content.replace(old, new)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)

for root, _, files_list in os.walk(r"d:\SilphCut\backend"):
    for f in files_list:
        if f.endswith('.py'):
            p = os.path.join(root, f)
            replace_in_file(p, "from ...core.asset_manager import AssetManager", "from ...storage.manager import AssetManager")
            replace_in_file(p, "from ..core.asset_manager import AssetManager", "from ..storage.manager import AssetManager")
            replace_in_file(p, "from app.core.asset_manager import AssetManager", "from app.storage.manager import AssetManager")

# 5. Patch canonical steps completely
canonical_steps_content = """from . import PipelineStep
from ..context import PipelineContext
from ...storage.manager import AssetManager
from ...contracts.providers import DownloaderContract

class DownloadVideoStep(PipelineStep):
    def __init__(self, provider: DownloaderContract):
        self.provider = provider
        
    @property
    def name(self) -> str:
        return "URL_TO_VIDEO"
        
    async def validate_input(self, context: PipelineContext) -> bool:
        return "url" in context.runtime_variables
        
    async def before_execute(self, context: PipelineContext) -> None:
        pass
        
    async def execute(self, context: PipelineContext, asset_manager: AssetManager) -> None:
        url = context.runtime_variables["url"]
        
        asset = asset_manager.create_video_asset(
            owner_job=context.job.id,
            owner_step=self.name,
            creator_provider="YOUTUBE_DL",
            extension="mp4"
        )
        
        out_path = asset.local_path()
        context.video = self.provider.download_video(url, out_path, context)
        
    async def after_execute(self, context: PipelineContext) -> None:
        pass
        
    async def validate_output(self, context: PipelineContext) -> bool:
        return context.video is not None
        
    async def rollback(self, context: PipelineContext) -> None:
        pass
        
    async def cleanup(self, context: PipelineContext) -> None:
        pass
"""
write_file(r"d:\SilphCut\backend\app\pipeline\steps\canonical_steps.py", canonical_steps_content)

# 6. Patch test_engine completely
test_engine_content = """import pytest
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
"""
write_file(r"d:\SilphCut\backend\tests\pipeline\test_engine.py", test_engine_content)
