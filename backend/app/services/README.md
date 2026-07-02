# Services Module

## Responsibility
Application business rules that orchestrate domain models, contracts, and the pipeline engine for specific use cases.

## Allowed Dependencies
- `domain`, `contracts`, `pipeline`, `core`, `config`, `providers`

## Forbidden Dependencies
- `api` module (services should be transport-agnostic)

## Typical Usage
A `VideoProcessingService` that configures a `PipelineEngine`, registers steps from `providers`, and starts the execution.
