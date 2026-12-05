---
name: ff-prove
description: "Use in the proof stage of a falsify-first investigation: write complete proofs for surviving claims, state every hypothesis, and label the rest honestly as cited, empirical, conjecture or incomplete."
---

# falsify-first: prove

Follow `protocol/04-prove.md` exactly, under `protocol/rules.md` and `protocol/claim-status.md`.
This summary does not replace them.

1. Write each proof in `proofs/<ID>.md` with all hypotheses explicit (edge cases, conventions, minimality).
2. Check lemmas against the data; checks are evidence, not part of the proof.
3. `ffi claim evidence <ID> --kind proof --locator proofs/<ID>.md`, then `ffi claim update <ID> --status proved --reason ...`.
4. A gap or unchecked citation means `incomplete`. Gate: `ffi advance`.

Paths: this skill lives in `skills/ff-prove/` of the falsify-first repository (or Claude Code
plugin), so the repository root is two directories up from this file. Run the CLI as `ffi` if it is
installed, otherwise as `<repo root>/bin/ffi`. `ffi protocol prove` prints the protocol file if you
cannot open it directly.
