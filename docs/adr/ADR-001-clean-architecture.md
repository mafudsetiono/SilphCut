# ADR 001: Clean Architecture

## Status
Accepted

## Context
SilphCut needs to be maintainable for years, supporting many AI modules. Tightly coupled code will lead to a rewrite.

## Decision
We will use Clean Architecture. The innermost layer is the Domain (pure business rules), surrounded by Contracts, Pipeline Engine, and finally external frameworks (FastAPI/CLI) and concrete Providers.

## Consequences
- Business logic is isolated from frameworks.
- Easy to swap out any AI provider.
- Slightly more boilerplate upfront.
