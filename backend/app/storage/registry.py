from abc import ABC, abstractmethod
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
