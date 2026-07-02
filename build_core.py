import os

files = {
    "backend/app/core/exceptions/__init__.py": """class SilphCutException(Exception):\n    \"\"\"Base exception for all SilphCut custom errors.\"\"\"\n    pass\n\nclass PipelineError(SilphCutException):\n    \"\"\"Base error for pipeline execution failures.\"\"\"\n    pass\n\nclass ProviderError(SilphCutException):\n    \"\"\"Base error for third-party provider failures.\"\"\"\n    pass\n""",
    "backend/app/core/logging/__init__.py": """import logging\n\ndef get_logger(name: str) -> logging.Logger:\n    logger = logging.getLogger(name)\n    if not logger.handlers:\n        handler = logging.StreamHandler()\n        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')\n        handler.setFormatter(formatter)\n        logger.addHandler(handler)\n        logger.setLevel(logging.INFO)\n    return logger\n""",
    "backend/app/core/progress/__init__.py": """from pydantic import BaseModel\nfrom typing import Optional\n\nclass ProgressUpdate(BaseModel):\n    job_id: str\n    step_name: str\n    percent: float\n    message: Optional[str] = None\n""",
    "backend/app/core/asset_manager/__init__.py": """import os\nfrom pathlib import Path\nfrom typing import Optional\n\nclass AssetManager:\n    \"\"\"Manages localized file generation and storage paths.\"\"\"\n    \n    def __init__(self, base_path: str):\n        self.base_path = Path(base_path)\n    \n    def get_download_path(self, job_id: str, filename: str) -> Path:\n        return self._build_path('downloads', job_id, filename)\n\n    def get_audio_path(self, job_id: str, filename: str) -> Path:\n        return self._build_path('audio', job_id, filename)\n\n    def get_transcript_path(self, job_id: str, filename: str) -> Path:\n        return self._build_path('transcripts', job_id, filename)\n\n    def _build_path(self, folder: str, job_id: str, filename: str) -> Path:\n        path = self.base_path / folder / job_id\n        path.mkdir(parents=True, exist_ok=True)\n        return path / filename\n""",
    "backend/app/config/feature_flags.py": """from pydantic_settings import BaseSettings\n\nclass FeatureFlags(BaseSettings):\n    enable_local_llm: bool = False\n    \n    class Config:\n        env_prefix = "FF_"\n        \nfeature_flags = FeatureFlags()\n""",
    "backend/app/config/paths.py": """from pydantic_settings import BaseSettings\nfrom pathlib import Path\n\nclass PathSettings(BaseSettings):\n    storage_dir: Path = Path("../../storage")\n\npath_settings = PathSettings()\n""",
    "backend/app/config/app.py": """from pydantic_settings import BaseSettings\n\nclass AppSettings(BaseSettings):\n    env: str = "development"\n    log_level: str = "INFO"\n\napp_settings = AppSettings()\n"""
}

base = r"d:\SilphCut"
for filepath, content in files.items():
    full_path = os.path.join(base, filepath)
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
