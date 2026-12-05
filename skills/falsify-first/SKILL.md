---
name: falsify-first
description: "Use when the user wants to investigate, test or stress-test a research idea, hypothesis or conjecture stated in plain English. Drives a falsification-first investigation (formalize, literature, falsify, prove, audit, report, publish) with a machine-checked claim ledger, aiming to kill weak ideas quickly and honestly."
---

# falsify-first (orchestrator)

Read `AGENTS.md`, `protocol/rules.md` and `protocol/claim-status.md` at the repository root (two
directories up from this file). They are the source of truth; this skill only sequences them.

1. `ffi init "<the idea, verbatim>" --author "<your tool/model id>"`, then work inside the new folder.
2. Loop: `ffi stage` → read the stage's protocol file → do it (the stage skills `ff-formalize`,
   `ff-literature`, `ff-falsify`, `ff-prove`, `ff-audit`, `ff-report`, `ff-publish` summarize each)
   → record claims and evidence with `ffi claim ...` → `ffi check` → `ffi advance`.
3. If `ffi advance` refuses, fix what it prints. Never edit claims.json or stage.json by hand to get
   past a gate.
4. At the audit stage, do not audit your own claims: run `ffi brief` and ask the user to run the
   brief in a fresh session of a different model (in Claude Code, the `auditor` subagent is a
   fallback, not a substitute for a different model or a human).
5. Tell the user early and plainly when the idea is ill-posed, already known, or refuted. That is a
   result, not a failure.

Run the CLI as `ffi` if installed, otherwise `<repo root>/bin/ffi` (standard-library Python 3.9+).
