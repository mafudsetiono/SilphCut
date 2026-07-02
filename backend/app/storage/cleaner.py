from .providers import StorageProvider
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
