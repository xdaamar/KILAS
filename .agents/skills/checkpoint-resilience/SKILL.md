---
name: checkpoint-resilience
description: Manages task partitioning and state recovery for rate-limit resilience. Breaks large tasks into atomic milestones saved to Git.
---

# Checkpoint Resilience: Fault-Tolerant Step Partitioner

## Core Philosophy
If a task cannot safely finish in a single execution or if quota runs out midway, progress must never be lost. Every unit of work must be atomic and checkpointed.

## Rules of Engagement
1. **Step Estimation**: Before executing large tasks, calculate turns and partition into Part 1, Part 2, etc.
2. **Milestone Checkpointing**: After each major stage, immediately commit progress to Git with a descriptive checkpoint message.
3. **Idempotent Resumption**: Structure code and scripts so that restarting a failed or paused run does not corrupt or duplicate existing data.
4. **Graceful Handover**: If a 429 rate limit or quota ceiling approaches, record the exact next step and invite the user to resume after quota reset.
