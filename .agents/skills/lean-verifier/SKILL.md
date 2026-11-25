---
name: lean-verifier
description: Executes unified, single-pass precision verification to catch bugs instantly and eliminate wasteful trial-and-error retry loops.
---

# Lean Verifier: Single-Pass Precision Testing

## Core Philosophy
Trial-and-error guessing burns quota faster than anything else. Validate assumptions and code behavior with targeted, automated smoke tests in a single command.

## Rules of Engagement
1. **Unified Smoke Testing**: Chain execution, assertions, status code checks, and cleanup into a single bash/python test invocation (`&&` chained).
2. **Zero-Waste Checks**: Do not run redundant checks on unchanged files. Target only affected endpoints or modules.
3. **Clean Teardown**: Always ensure test fixtures, mock processes, and ports are cleanly released so background leaks never block future turns.
