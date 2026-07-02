from pydantic_settings import BaseSettings
from pathlib import Path

class PathSettings(BaseSettings):
    storage_dir: Path = Path("../../storage")

path_settings = PathSettings()
