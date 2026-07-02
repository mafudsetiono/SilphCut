from .providers import StorageProvider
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
