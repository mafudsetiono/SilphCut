# Canonical Data Flow Specification

This document defines the strict, invariant data transformations within the SilphCut architecture. It dictates how strongly-typed domain models evolve throughout the lifecycle of a processing job. The Pipeline Engine strictly orchestrates these transitions and cannot bypass them.

## Summary Table

| Step | Input Object | Output Object | Responsible Module | Validation Rules | Failure Conditions | Generated Assets |
|---|---|---|---|---|---|---|
| 1. URL to Video | YouTube URL (str) | `Video` | `DownloaderContract` | URL accessible, valid output path | Timeout, Geo-block, Invalid URL | Raw video file (`storage/downloads/`) |
| 2. Video to Audio | `Video` | `Audio` | `AudioExtractorContract` | Source video exists, non-zero audio | Corrupted video, FFmpeg error | Audio file (`storage/audio/`) |
| 3. Audio to Transcript | `Audio` | `Transcript` | `TranscriberContract` | Audio exists, valid timestamps | Whisper OOM, Inference timeout | JSON/VTT transcript file (`storage/transcripts/`) |
| 4. Transcript to Analysis | `Transcript` | `Analysis` | `LLMAnalyzerContract` | Transcript not empty, has hook scores | Rate limit, Context exceeded | Memory object (or `storage/cache/`) |
| 5. Analysis to Candidate Clips | `Analysis`, `Video` | `List[Clip]` | `ClipSelectorContract` | Timestamps within video limits | No clips meet threshold | Metadata only (no heavy assets yet) |
| 6. Clip to Subtitle | `Clip` | `Subtitle` | `SubtitleGeneratorContract` | Valid text segments | Font rendering error, conversion fail | Subtitle file (`storage/subtitles/`) |
| 7. Clip + Subtitle to Export | `Clip`, `Subtitle` | `ExportResult` | `VideoExporterContract` | Source assets exist, valid resolution | FFmpeg fail, Out of disk space | Final Rendered MP4 (`storage/exports/`) |

## 1. URL to Video
- **Input**: YouTube URL (String)
- **Output**: `Video` (Entity)
- **Responsible Module**: `DownloaderContract`
- **Validation Rules**: URL must be accessible; output file must exist on disk.
- **Error Conditions**: Network timeout, Geo-block, Invalid URL.
- **Asset Ownership**: Creates the raw video file asset in `storage/downloads/`.

## 2. Video to Audio
- **Input**: `Video` (Entity)
- **Output**: `Audio` (Entity)
- **Responsible Module**: `AudioExtractorContract`
- **Validation Rules**: Video file must exist; Audio must have > 0 duration.
- **Error Conditions**: Corrupted video file, FFmpeg exception.
- **Asset Ownership**: Creates the extracted audio asset in `storage/audio/`.

## 3. Audio to Transcript
- **Input**: `Audio` (Entity)
- **Output**: `Transcript` (Entity)
- **Responsible Module**: `TranscriberContract`
- **Validation Rules**: Audio must be accessible; transcript segments must have valid timestamps.
- **Error Conditions**: Whisper OOM, Inference timeout.
- **Asset Ownership**: Creates the raw transcript JSON/VTT asset in `storage/transcripts/`.

## 4. Transcript to Analysis
- **Input**: `Transcript` (Entity)
- **Output**: `Analysis` (Entity)
- **Responsible Module**: `LLMAnalyzerContract`
- **Validation Rules**: Transcript must not be empty; analysis must include required hook scores and reasoning.
- **Error Conditions**: LLM rate limit, Context window exceeded, Malformed JSON response.
- **Asset Ownership**: Memory-only entity (or serialized to `storage/cache/`).

## 5. Analysis to Candidate Clips
- **Input**: `Analysis` (Entity), `Video` (Entity)
- **Output**: List of `Clip` (Entity)
- **Responsible Module**: `ClipSelectorContract`
- **Validation Rules**: Timestamps must fall within video boundaries; scores must be normalized.
- **Error Conditions**: No valid clips found meeting threshold.
- **Asset Ownership**: Candidate metadata stored; no heavy assets generated yet.

## 6. Selected Clip to Subtitle
- **Input**: `Clip` (Entity)
- **Output**: `Subtitle` (Entity)
- **Responsible Module**: `SubtitleGeneratorContract`
- **Validation Rules**: Clip must have valid text segments.
- **Error Conditions**: Font rendering errors, format conversion failure.
- **Asset Ownership**: Creates subtitle asset in `storage/subtitles/`.

## 7. Selected Clip + Subtitle to ExportResult
- **Input**: `Clip` (Entity), `Subtitle` (Entity)
- **Output**: `ExportResult` (Entity)
- **Responsible Module**: `VideoExporterContract`
- **Validation Rules**: Source assets must exist; output resolution must match constraints.
- **Error Conditions**: FFmpeg rendering failure, out of disk space.
- **Asset Ownership**: Creates the final rendered MP4 asset in `storage/exports/`.
