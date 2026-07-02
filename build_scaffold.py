import os

readmes = {
    "backend/app/domain/README.md": """# Domain Module\n\n## Responsibility\nContains pure enterprise business rules, entities, and value objects. This is the innermost layer of the application.\n\n## Allowed Dependencies\n- Built-in Python types\n- Value objects (from `domain/value_objects`)\n\n## Forbidden Dependencies\n- Any external libraries (except standard library and Pydantic for validation if strictly needed as a DTO boundary, though pure dataclasses are preferred)\n- Any other module in the application (contracts, pipeline, core, etc.)\n\n## Typical Usage\nDefine strongly typed structures like `Video`, `Audio`, and `PipelineJob` to pass data safely across boundaries without primitive obsession.\n""",
    "backend/app/contracts/README.md": """# Contracts Module\n\n## Responsibility\nDefines stable interfaces (Abstract Base Classes) for communication between different layers and providers.\n\n## Allowed Dependencies\n- `domain` module (Entities and Value Objects)\n\n## Forbidden Dependencies\n- `pipeline` module\n- `providers` module (concrete implementations)\n- `services` or `api` modules\n\n## Typical Usage\nDefine Provider interfaces like `LLMProvider` or `DownloaderProvider` that concrete implementations will inherit from.\n""",
    "backend/app/pipeline/README.md": """# Pipeline Engine Module\n\n## Responsibility\nThe core runtime of SilphCut. Orchestrates the execution of AI processing steps, manages state context, and tracks progress.\n\n## Allowed Dependencies\n- `domain` module\n- `contracts` module\n- `core` module (for progress, exceptions, logging, asset management)\n\n## Forbidden Dependencies\n- `providers` module (pipeline steps should rely on `contracts`)\n- `api` or `services` modules\n\n## Typical Usage\nExecute a sequence of steps (e.g., Download -> Extract Audio -> Transcribe) while maintaining `PipelineContext` and reporting progress via `PipelineJob`.\n""",
    "backend/app/core/README.md": """# Core Module\n\n## Responsibility\nCentralized core logic, including structured logging, base exceptions, progress reporting, and the AssetManager for file handling.\n\n## Allowed Dependencies\n- `domain` module (if needed for typings)\n- Third-party utilities (e.g., logging libraries)\n\n## Forbidden Dependencies\n- `pipeline`, `providers`, `services`, `api` modules\n\n## Typical Usage\nImport `AssetManager` to generate safe file paths, or `get_logger()` to write structured logs.\n""",
    "backend/app/config/README.md": """# Config Module\n\n## Responsibility\nDecentralized configuration management, split by domains/modules (e.g., app, llm, feature_flags).\n\n## Allowed Dependencies\n- `pydantic-settings` or similar configuration loaders\n\n## Forbidden Dependencies\n- Business logic modules\n\n## Typical Usage\nImport typed settings like `from config.llm import llm_settings`.\n""",
    "backend/app/providers/README.md": """# Providers Module (Infrastructure)\n\n## Responsibility\nContains all concrete implementations of the interfaces defined in the `contracts` module.\n\n## Allowed Dependencies\n- `contracts` module\n- `domain` module\n- `core` module (for logging, asset management)\n- `config` module\n- External SDKs and libraries (e.g., google-genai, openai, yt-dlp, ffmpeg-python)\n\n## Forbidden Dependencies\n- `pipeline` module (providers should be unaware of how they are orchestrated)\n- `api` module\n\n## Typical Usage\nImplement the `LLMProvider` contract using the Gemini API inside `providers/llm/gemini/`.\n""",
    "backend/app/services/README.md": """# Services Module\n\n## Responsibility\nApplication business rules that orchestrate domain models, contracts, and the pipeline engine for specific use cases.\n\n## Allowed Dependencies\n- `domain`, `contracts`, `pipeline`, `core`, `config`, `providers`\n\n## Forbidden Dependencies\n- `api` module (services should be transport-agnostic)\n\n## Typical Usage\nA `VideoProcessingService` that configures a `PipelineEngine`, registers steps from `providers`, and starts the execution.\n""",
    "backend/app/api/README.md": """# API Module (Delivery Mechanism)\n\n## Responsibility\nThe entrypoint of the application via FastAPI. Handles HTTP requests, input validation, and delegates work to `services` or `pipeline`.\n\n## Allowed Dependencies\n- `services`, `pipeline`, `domain`, `core`, `config`\n\n## Forbidden Dependencies\n- Should not contain business logic directly.\n\n## Typical Usage\nFastAPI routers for triggering video processing jobs or checking their progress.\n"""
}

for path, content in readmes.items():
    filepath = os.path.join(r"d:\\SilphCut", path)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

app_dir = r"d:\\SilphCut\\backend\\app"
for root, dirs, files in os.walk(app_dir):
    init_path = os.path.join(root, "__init__.py")
    if not os.path.exists(init_path):
        with open(init_path, "w", encoding="utf-8") as f:
            f.write("")

with open(r"d:\\SilphCut\\backend\\tests\\__init__.py", "w", encoding="utf-8") as f:
    f.write("")
