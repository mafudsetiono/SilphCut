# ADR 002: Pipeline Engine as Core

## Status
Accepted

## Context
SilphCut is fundamentally a data processing application (Video -> Audio -> Transcript -> Clips -> Subtitles -> Shorts), not a CRUD app.

## Decision
The Pipeline Engine is the central runtime. FastAPI is merely an API boundary that triggers pipeline jobs. The pipeline strictly defines a `PipelineStep` lifecycle (`validate_input`, `before_execute`, `execute`, `after_execute`, `validate_output`, `rollback`, `cleanup`).

## Consequences
- Easy to add new processing steps.
- State management and progress reporting are centralized.
- FastAPI routes remain extremely thin.
