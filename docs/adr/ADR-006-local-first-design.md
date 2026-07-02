# ADR 006: Local-First Design

## Status
Accepted

## Context
SilphCut V1 is entirely local. No cloud, no database.

## Decision
All state, assets, and processing must occur locally. We will structure storage folders clearly to accommodate future cloud extensions, but default to local disk.

## Consequences
- Zero cloud costs for the user.
- No authentication required.
- Data privacy is guaranteed.
