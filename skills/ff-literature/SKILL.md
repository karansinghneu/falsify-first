---
name: ff-literature
description: "Use in the literature stage of a falsify-first investigation: find whether each precise claim is already known under another name, cite primary sources with theorem numbers, and set each claim's novelty."
---

# falsify-first: literature

Follow `protocol/02-literature.md` exactly, under `protocol/rules.md` and `protocol/claim-status.md`.
This summary does not replace them.

1. Search in the vocabulary of every neighbouring field; read primary sources, not abstracts.
2. Fill `literature/map.md` (close matches with theorem numbers, exact differences, search log).
3. Set novelty: `ffi claim update C1 --novelty known|partly-known|not-found|n/a`; mark known theorems `cited` with a `citation` entry.
4. A negative search is not proof of novelty. Gate: `ffi advance`.

Paths: this skill lives in `skills/ff-literature/` of the falsify-first repository (or Claude Code
plugin), so the repository root is two directories up from this file. Run the CLI as `ffi` if it is
installed, otherwise as `<repo root>/bin/ffi`. `ffi protocol literature` prints the protocol file if you
cannot open it directly.
