# ADR 007: Asset Management

## Status
Accepted

## Context
The pipeline generates many temporary and persistent files (video, audio, transcripts, clips). Hardcoding paths inside steps leads to conflicts and mess.

## Decision
An `AssetManager` in the `core` module will handle all file paths, caching, and cleanup. Pipeline steps must request file paths from the `AssetManager`.

## Consequences
- Centralized control over local storage.
- Prevents disk space exhaustion by ensuring proper cleanup.
