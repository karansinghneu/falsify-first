---
name: ff-formalize
description: "Use when starting a falsify-first investigation or when a research idea is still vague: restate it literally, check whether it is ill-posed or trivial, make it precise relative to what it depends on, and register falsifiable claims in the ledger."
---

# falsify-first: formalize

Follow `protocol/01-formalize.md` exactly, under `protocol/rules.md` and `protocol/claim-status.md`.
This summary does not replace them.

1. Restate the idea literally, then hunt for degeneracy: trivially true, trivially false, or relative to an unstated engine/model/distribution.
2. Write precise definitions and candidate claims in `formalization/definitions.md`; remove every `TODO(ffi)` marker.
3. Register each claim, including the strongest form of the hypothesis: `ffi claim add "..." --id C1`.
4. Gate: `ffi advance`.

Paths: this skill lives in `skills/ff-formalize/` of the falsify-first repository (or Claude Code
plugin), so the repository root is two directories up from this file. Run the CLI as `ffi` if it is
installed, otherwise as `<repo root>/bin/ffi`. `ffi protocol formalize` prints the protocol file if you
cannot open it directly.
