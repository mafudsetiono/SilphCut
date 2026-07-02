from uuid import UUID

class AssetLocator:
    @staticmethod
    def generate_logical_path(category: str, job_id: str, asset_id: UUID, extension: str) -> str:
        return f"{category}/{job_id}/{asset_id}.{extension}"
