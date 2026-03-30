---
name: long-range-memory
description: Use this skill when the novel is long enough that raw chapters can no longer be passed directly as context. It defines how to compress memory without losing canon.
---

# Purpose
Keep long-form context small, stable, and recallable.

# Compression policy
1. Recent 2 chapters: allow raw text snippets.
2. Recent 10 chapters: use summaries only.
3. Older chapters: retrieve by canon, timeline, thread ledger, and volume summary.
4. End of each volume, generate:
   - volume summary
   - unresolved threads report
   - character state snapshots
   - faction change summary

# Hard rules
- Never send dozens of full chapters into context.
- Prefer structured state over prose when both exist.
- Every new locked fact must be stored in canon ledger.
