# ADR 003: Provider Pattern

## Status
Accepted

## Context
We will use various third-party services and models (YouTube, TikTok, Whisper, Gemini, OpenAI, Claude). Hardcoding them prevents flexibility.

## Decision
All external integrations must be abstracted behind `Provider` interfaces in the `contracts` module. The `pipeline` and `services` layers only interact with these interfaces.

## Consequences
- Swapping OpenAI for a Local LLM requires zero changes to the core business logic.
- Mocking dependencies for testing is trivial.
