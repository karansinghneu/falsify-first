---
name: ff-audit
description: "Use in the audit stage of a falsify-first investigation, or when asked to independently audit its claims: generate the audit brief, run it in a fresh session of a different model, and record independent verdicts."
---

# falsify-first: audit

Follow `protocol/05-audit.md` exactly, under `protocol/rules.md` and `protocol/claim-status.md`.
This summary does not replace them.

1. Author: run `ffi brief` and give `audit/BRIEF.md` to a fresh session, preferably a different model or vendor, and to a human for key claims.
2. Auditor: never reuse the author's code or proofs; write only in `audit/<your-id>/`; classify each claim in one of the five classes.
3. Record: `ffi claim evidence <ID> --kind audit --by "<auditor id>" --independent --verdict <class> --locator audit/<your-id>/REPORT.md`.
4. Resolve disagreements with dated status changes. Gate: `ffi advance` (`ffi check --audit` must pass).

Paths: this skill lives in `skills/ff-audit/` of the falsify-first repository (or Claude Code
plugin), so the repository root is two directories up from this file. Run the CLI as `ffi` if it is
installed, otherwise as `<repo root>/bin/ffi`. `ffi protocol audit` prints the protocol file if you
cannot open it directly.
