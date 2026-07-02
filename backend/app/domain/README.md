# Domain Module

## Responsibility
Contains pure enterprise business rules, entities, and value objects. This is the innermost layer of the application.

## Allowed Dependencies
- Built-in Python types
- Value objects (from `domain/value_objects`)

## Forbidden Dependencies
- Any external libraries (except standard library and Pydantic for validation if strictly needed as a DTO boundary, though pure dataclasses are preferred)
- Any other module in the application (contracts, pipeline, core, etc.)

## Typical Usage
Define strongly typed structures like `Video`, `Audio`, and `PipelineJob` to pass data safely across boundaries without primitive obsession.
