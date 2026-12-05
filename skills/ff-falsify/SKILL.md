---
name: ff-falsify
description: "Use in the falsification stage of a falsify-first investigation: attack every claim with known theorems, adversarial constructions and exact small-case computation, and record counterexamples in the ledger."
---

# falsify-first: falsify

Follow `protocol/03-falsify.md` exactly, under `protocol/rules.md` and `protocol/claim-status.md`.
This summary does not replace them.

1. Attack the strongest claim first. Known lower bounds and impossibility results are the best weapons.
2. Compute exactly on small cases with a brute-force reference; save code, command and output under `experiments/`.
3. Log every attack per claim id in `experiments/falsification.md`.
4. Record `counterexample` or `computation` evidence, then update statuses. Computation never proves. Gate: `ffi advance`.

Paths: this skill lives in `skills/ff-falsify/` of the falsify-first repository (or Claude Code
plugin), so the repository root is two directories up from this file. Run the CLI as `ffi` if it is
installed, otherwise as `<repo root>/bin/ffi`. `ffi protocol falsify` prints the protocol file if you
cannot open it directly.
