# SilphCut

SilphCut is a modular, local AI Processing Framework for generating and managing short-form video clips using Clean Architecture.

## Features
- AI Pipeline Engine with strict lifecycles.
- Storage Management System.
- YouTube Ingestion (yt-dlp).
- Media Processing (FFmpeg).
- Speech Intelligence Engine (faster-whisper).
- Clean Architecture (Domain, Pipeline, Storage, Providers).

## Architecture Overview
SilphCut heavily utilizes a Domain-Driven Design approach where Core Domain models drive the interfaces. The `PipelineEngine` dynamically loads `PipelineStep`s to fulfill processing, and all storage accesses go strictly through the `AssetManager`.

## Pipeline Diagram
```
Video -> MediaProcessor -> MediaBundle -> SpeechProvider -> TranscriptBundle -> [LLM Analysis] -> [Clip Generator] -> Export
```

## Technology Stack
- **Language**: Python 3.12
- **Web Framework**: FastAPI
- **Processors**: yt-dlp, FFmpeg, faster-whisper (CTranslate2)
- **Dependency Management**: uv

## Quick Start
```bash
cd backend
uv sync
uv run uvicorn app.main:app --reload
```

## Current Sprint Status
- **Sprint 7.5**: Completed - Repository & Project Hygiene Refactoring.
- **Next**: Sprint 8.

## License
MIT License
