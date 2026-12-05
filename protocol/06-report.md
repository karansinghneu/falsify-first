# Stage 6: Report

## Goal

Write an honest report whose every claim matches its ledger status, that leads with the plain
answer (including "the idea is false" or "this already exists"), and that says what could not be
verified.

## Inputs

* the ledger, all stage outputs, audit reports

## Procedure

1. **Render the ledger**: `ffi report` writes `report/claims_table.md` with a status badge for
   every claim, its evidence, its history and the dated corrections.
2. **Write `report/REPORT.md`**, starting from the template:
   * a title that says what kind of work it is, e.g. "A Falsification-First Investigation of X";
   * a dated header, then a **corrections block**: every correction with its date, newest last,
     never deleted;
   * a plain-English summary that gives the answer first, including negative answers;
   * why the literal idea failed (if it did) and what replaced it;
   * the literature map, with exact differences;
   * counterexamples, then results, each labelled with its claim id and status;
   * an **honest novelty section**: what is known, what is a rediscovery, what may be new and how
     confident you are (a negative search is not proof of novelty);
   * a section headed **"What we could not verify"**;
   * references to primary sources with theorem numbers.
3. **Use status words exactly.** "Theorem" and "proved" only for `proved` claims (and cited
   theorems). Conjectures are called conjectures; computations are called computations.
4. **Run `ffi check`.** It flags lines in report/ that call a non-proved claim a theorem or
   "proved". Fix the text, or add `ffi: ignore` to a line only when the usage is correct (for
   example "C3 is not proved").
5. **Make it reproducible**: every number points to a command and a file.

## Outputs

* `report/REPORT.md`, `report/claims_table.md`

## Exit gate

Checked by `ffi advance`: `report/REPORT.md` exists without `TODO(ffi)` markers and has a section
headed "What we could not verify"; `report/claims_table.md` exists; `ffi check` passes with audit
rules enforced.

Judgement: a skeptical expert reading only the summary would not be misled about what is proved.

## Common failure modes (from the worked example)

* **Burying the negative result.** The decisive-sat summary opens with "once the idea is made
  precise, it becomes something that already exists, and the strong form of the hypothesis is
  false." That sentence is the main result.
* **Silent edits.** Each later change (new proofs, corrections after review, a prior-art check) was
  added as a dated note at the top and in place, and the superseded statements were kept and marked.
* **Prose drifting from the ledger.** A conjecture was promoted to "Theorem C1" only once its proof
  existed, and the report still says it has no external reader.
