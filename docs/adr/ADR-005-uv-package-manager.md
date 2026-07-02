# ADR 005: UV Package Manager

## Status
Accepted

## Context
Dependency management in Python can be slow and fragmented (pip, poetry, pipenv).

## Decision
We will use `uv` exclusively for dependency management and environment isolation, relying on `pyproject.toml`.

## Consequences
- Extremely fast dependency resolution and installation.
- Unified workflow for environments and packaging.
