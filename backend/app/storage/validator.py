from ..domain.assets import Asset

class AssetValidator:
    def validate_size(self, asset: Asset, max_bytes: int) -> bool:
        return asset.size_bytes <= max_bytes
        
    def validate_extension(self, asset: Asset, allowed: list[str]) -> bool:
        return asset.extension in allowed
