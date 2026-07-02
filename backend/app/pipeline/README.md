# Pipeline Engine Module

## Responsibility
The core runtime of SilphCut. Orchestrates the execution of AI processing steps, manages state context, and tracks progress.

## Allowed Dependencies
- `domain` module
- `contracts` module
- `core` module (for progress, exceptions, logging, asset management)

## Forbidden Dependencies
- `providers` module (pipeline steps should rely on `contracts`)
- `api` or `services` modules

## Typical Usage
Execute a sequence of steps (e.g., Download -> Extract Audio -> Transcribe) while maintaining `PipelineContext` and reporting progress via `PipelineJob`.
