---
name: ff-publish
description: "Use at the end of a falsify-first investigation to publish and establish priority: public repository, archived DOI, arXiv note for proved results, and a short email to experts."
---

# falsify-first: publish

Follow `protocol/07-publish.md` exactly, under `protocol/rules.md` and `protocol/claim-status.md`.
This summary does not replace them.

1. Public repository with report, claims.json, code, data, LICENSE and CITATION.cff.
2. Archive a release with a DOI (e.g. Zenodo); add it to README and CITATION.cff.
3. arXiv or workshop note only for `proved`/`cited` claims; email one or two experts with a specific question.
4. Fill `report/PUBLICATION.md`, then `ffi advance` to finish. Never publish or push without the user's explicit go-ahead.

Paths: this skill lives in `skills/ff-publish/` of the falsify-first repository (or Claude Code
plugin), so the repository root is two directories up from this file. Run the CLI as `ffi` if it is
installed, otherwise as `<repo root>/bin/ffi`. `ffi protocol publish` prints the protocol file if you
cannot open it directly.
