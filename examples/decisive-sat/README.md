# Worked example: decisive-sat

This folder is a falsify-first ledger reconstructed from a real investigation:

* Report: <https://github.com/karansinghneu/decisive-sat/blob/main/REPORT.md>,
  "Decisive Information in SAT: A Falsification-First Investigation of K(F)"
* Code, data and logs: <https://github.com/karansinghneu/decisive-sat>
* Archived release: Zenodo, DOI [10.5281/zenodo.24708367](https://doi.org/10.5281/zenodo.24708367)

The framework was extracted from this project after the fact, so the ledger is a reconstruction,
not a record the project kept as it went. Every status comes from REPORT.md. Where a history entry
applies falsify-first's definitions to the report's dated notes (for example, the first version's
proof *sketch* of Theorem 4.4 is recorded as `incomplete`), the entry says "reconstructed".

```bash
ffi -C examples/decisive-sat check        # passes, with 5 audit-pending warnings
ffi -C examples/decisive-sat claim list
ffi -C examples/decisive-sat report --stdout
```

## What the ledger shows

| what happened | claims |
|---|---|
| The literal idea was ill-posed: K(F) = 0 for every formula | `LITERAL` (proved) |
| The strong hypothesis was false: linear lower bounds for every UP strategy | `STRONG` (refuted) |
| Once precise, the idea was a rediscovery | `SB_UP`, `DT_NONE` (cited, novelty known) |
| What survived and was proved | `T4.4`, `S5`, `C1` (proved) |
| A one-line identification from a cited theorem | `EDGE_RANK` (cited) |
| An external review downgraded two claims | `TWINS_SIGNED` (refuted), `NPH_RESDEPTH` (incomplete) |
| Open | `NPH_GFOREST` (conjecture) |
| Computation only | `TWINS_BLIND` (empirical) |

The full table, histories and the seven dated corrections from the report are in
[report/claims_table.md](report/claims_table.md).

## Why the stage is "audit", not "done"

The real project was published (repository and DOI) while several claims still lacked an
independent audit by someone other than their author. The report says so honestly: Theorem C1
"has not yet had an external reader", and its proof was written by the auditor who also checked it
computationally, so no one independent has read it. Under falsify-first's gates the investigation
would still be in the audit stage. `ffi check` passes here but warns that `LITERAL`, `T4.4`, `C1`,
`S5` and `TWINS_BLIND` are waiting for an independent audit. `ffi advance` would refuse.

Two other details are recorded on purpose:

* The reproducibility audit re-ran the author's tests in a clean clone. That is recorded as
  computation evidence on `T4.4`, not as an independent audit, because it reuses the author's code.
* The independent ladder solver (`independent/ladders/`) shares no code with the main package, so it
  is good evidence for `C1`'s values. It is still evidence, not proof.
