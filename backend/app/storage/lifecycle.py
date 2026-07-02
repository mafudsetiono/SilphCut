from .cleaner import AssetCleaner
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
