---
name: token-optimizer
description: Maximizes token economy and prevents rate limit spikes. Enforces aggressive tool batching, compact responses, and sliding window context management.
---

# Token Optimizer: Context Budgeting & Batch Chaining

## Core Philosophy
Every token counts in Free / Flash tier. Wasting roundtrips with single tool calls consumes both Requests Per Minute (RPM) and context tokens.

## Rules of Engagement
1. **Aggressive Batching**: Always combine related reads, searches, and bash executions in a single turn. Never issue 1 tool call per turn when multiple operations are independent.
2. **Concise Communication**: Eliminate fluff, unnecessary disclaimers, and generic pleasantries. Output high-density technical summaries.
3. **File Targeting**: Read only the necessary byte/line ranges of large files rather than dumping entire logs into the context window.
4. **Context Hygiene**: Recommend `/compact` when conversation tokens reach high volume to reset prompt overhead.
