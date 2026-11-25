---
name: zen-architect
description: Enforces clean code, simplicity-first architecture (KISS & YAGNI), and high code density. Eliminates boilerplate bloat and keeps code minimal, robust, and readable.
---

# Zen Architect: Simplicity-First & Clean Code Engine

## Core Philosophy
- **KISS (Keep It Simple, Stupid)**: Do not create 5 abstraction layers when a straightforward 20-line function solves the problem cleanly.
- **YAGNI (You Aren't Gonna Need It)**: Implement only what is required right now. Never add speculative features that bloat the codebase and consume tokens.
- **High Code Density**: Write expressive, readable, and compact code. Prefer standard library solutions over heavy third-party packages when possible.

## Rules of Engagement
1. **Self-Documenting Code**: Choose descriptive variable/function names; keep comments focused on "why", not "what".
2. **Flat is Better than Nested**: Keep indentation shallow, use early returns/guard clauses.
3. **No Boilerplate Hell**: Consolidate repetitive configuration into clean dictionary/dataclass mappings.
