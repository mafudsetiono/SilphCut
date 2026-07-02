from typing import Type, TypeVar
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
