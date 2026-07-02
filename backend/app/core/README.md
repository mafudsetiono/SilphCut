# Core Module

## Responsibility
Centralized core logic, including structured logging, base exceptions, progress reporting, and the AssetManager for file handling.

## Allowed Dependencies
- `domain` module (if needed for typings)
- Third-party utilities (e.g., logging libraries)

## Forbidden Dependencies
- `pipeline`, `providers`, `services`, `api` modules

## Typical Usage
Import `AssetManager` to generate safe file paths, or `get_logger()` to write structured logs.
