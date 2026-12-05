# Stage 7: Publish and establish priority

## Goal

Make the work public, citable and checkable, and put it in front of people who can judge it, without
claiming more than the ledger supports.

## Inputs

* a report that passed stage 6, the ledger, code and data

## Procedure

1. **Public repository** with the report, the ledger (claims.json), code, data, logs, a README with
   exact reproduction commands, a LICENSE (code and text), and a CITATION.cff.
2. **Archive a release with a DOI** (for example Zenodo's GitHub integration). This gives a
   citable, timestamped record of priority. Add the DOI to the README and CITATION.cff.
3. **arXiv or workshop note**, only if something is new and `proved` or carefully `cited`. Keep it
   short; state the novelty search and its limits. Conjectures may be stated as conjectures.
4. **Contact experts.** Email one or two researchers named in your literature map: one paragraph,
   the precise statement, how it relates to their work, the link and DOI. Ask a specific question
   (e.g. "is this known?"). Do not oversell.
5. **Keep the record live.** Later corrections go into the report as dated notes, into the ledger
   with `ffi correct`, and into a new archived version.

## Outputs

* `report/PUBLICATION.md`: the checklist, each item ticked or explained

## Exit gate

Checked by `ffi advance`: `report/PUBLICATION.md` exists without `TODO(ffi)` markers and `ffi check`
passes. Advancing from this stage marks the investigation `done`.

## Common failure modes (from the worked example)

* **Publishing claims that have not had an outside reader** without saying so. The decisive-sat
  report states this for Theorem C1 wherever C1 is mentioned.
* **Priority by blog post.** A DOI-backed archive (Zenodo, DOI 10.5281/zenodo.24708367 in the
  example) is citable and timestamped; a post is not.
* **An expert email that asks nothing.** Ask whether the result is known; it is the fastest
  literature search there is.
