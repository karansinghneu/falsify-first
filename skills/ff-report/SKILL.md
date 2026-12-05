---
name: ff-report
description: "Use in the report stage of a falsify-first investigation: write an honest report whose every claim matches its ledger status, with dated corrections and a section on what could not be verified."
---

# falsify-first: report

Follow `protocol/06-report.md` exactly, under `protocol/rules.md` and `protocol/claim-status.md`.
This summary does not replace them.

1. `ffi report` renders `report/claims_table.md`.
2. Write `report/REPORT.md`: answer first (including negative answers), dated corrections block, honest novelty, a section headed "What we could not verify".
3. Call something a theorem or "proved" only if the ledger says `proved` or `cited`; `ffi check` scans for this.
4. Gate: `ffi advance`.

Paths: this skill lives in `skills/ff-report/` of the falsify-first repository (or Claude Code
plugin), so the repository root is two directories up from this file. Run the CLI as `ffi` if it is
installed, otherwise as `<repo root>/bin/ffi`. `ffi protocol report` prints the protocol file if you
cannot open it directly.
