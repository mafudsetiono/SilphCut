# ADR 004: Domain Models and Value Objects

## Status
Accepted

## Context
Passing primitive data types (dicts, strings, ints) between modules (Primitive Obsession) leads to scattered validation logic and bugs.

## Decision
We will use strongly typed Domain Models (`Video`, `Audio`, `Transcript`) and Value Objects (`Timestamp`, `Duration`, `FilePath`) for all inter-module communication.

## Consequences
- Type safety across the entire application.
- Centralized validation rules within the models and value objects.
