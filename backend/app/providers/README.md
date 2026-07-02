# Providers Module (Infrastructure)

## Responsibility
Contains all concrete implementations of the interfaces defined in the `contracts` module.

## Allowed Dependencies
- `contracts` module
- `domain` module
- `core` module (for logging, asset management)
- `config` module
- External SDKs and libraries (e.g., google-genai, openai, yt-dlp, ffmpeg-python)

## Forbidden Dependencies
- `pipeline` module (providers should be unaware of how they are orchestrated)
- `api` module

## Typical Usage
Implement the `LLMProvider` contract using the Gemini API inside `providers/llm/gemini/`.
