# Config Module

## Responsibility
Decentralized configuration management, split by domains/modules (e.g., app, llm, feature_flags).

## Allowed Dependencies
- `pydantic-settings` or similar configuration loaders

## Forbidden Dependencies
- Business logic modules

## Typical Usage
Import typed settings like `from config.llm import llm_settings`.
