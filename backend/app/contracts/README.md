# Contracts Module

## Responsibility
Defines stable interfaces (Abstract Base Classes) for communication between different layers and providers.

## Allowed Dependencies
- `domain` module (Entities and Value Objects)

## Forbidden Dependencies
- `pipeline` module
- `providers` module (concrete implementations)
- `services` or `api` modules

## Typical Usage
Define Provider interfaces like `LLMProvider` or `DownloaderProvider` that concrete implementations will inherit from.
