# API Module (Delivery Mechanism)

## Responsibility
The entrypoint of the application via FastAPI. Handles HTTP requests, input validation, and delegates work to `services` or `pipeline`.

## Allowed Dependencies
- `services`, `pipeline`, `domain`, `core`, `config`

## Forbidden Dependencies
- Should not contain business logic directly.

## Typical Usage
FastAPI routers for triggering video processing jobs or checking their progress.
