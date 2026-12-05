# falsify-first instructions for GitHub Copilot

Copy this file to `.github/copilot-instructions.md` (or append it to an existing one).

When asked to investigate, test or stress-test a research idea, follow `AGENTS.md` at the
falsify-first repository root. The rules and stage procedures are in `protocol/`; read them there.

* Drive the work with the `ffi` CLI (`ffi init`, `ffi stage`, `ffi claim ...`, `ffi check`,
  `ffi advance`). Never edit claims.json or stage.json by hand.
* Falsify first. Computation is never a proof. A conjecture is never a theorem. Cite primary
  sources with theorem numbers. Date every correction. State what you could not verify.
* Do not audit your own claims: run `ffi brief` and hand `audit/BRIEF.md` to a different model or
  a human.
