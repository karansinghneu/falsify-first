# Stage 3: Falsify

## Goal

Try hard to break every claim, the strongest one first, with counterexamples, adversarial
constructions and exact small-case computation. Record every attack, successful or not.

## Inputs

* the ledger, `formalization/definitions.md`, `literature/map.md`

## Procedure

1. **Order the targets**: the strongest, most general claim first.
2. **Use known theorems as weapons.** Lower bounds, hardness results and impossibility theorems
   from the literature map often refute a universal claim outright. A cited theorem is a better
   counterexample than any experiment.
3. **Construct adversarial instances.** Build pairs that agree on everything a claim says matters
   but differ in the outcome (matched statistics, twins, encodings, padding, renaming).
4. **Compute exactly on small cases.** Write a brute-force reference first, then any faster method,
   and test them against each other. Prefer exact answers to estimates. Fix seeds. Save the code,
   the command, and the raw output under `experiments/`.
5. **Look for asymptotic traps.** Ask whether the small cases you can compute could hide the true
   behaviour (a linear lower bound with a tiny constant looks constant at n = 20).
6. **Record each attack** in `experiments/falsification.md`, one section per claim id: the attack,
   the command, the result, and what it implies.
7. **Update the ledger.** For a refuted claim: `ffi claim evidence <ID> --kind counterexample
   --locator experiments/<file>` then `ffi claim update <ID> --status refuted --reason ...`. For a
   claim supported only by computation: add `computation` evidence with `--command`, and mark it
   `empirical`. New conjectures suggested by the data go in with `ffi claim add`.
8. **Weaken and restate** refuted claims to their best surviving version, as new claims.

## Outputs

* `experiments/falsification.md` mentioning every claim id
* code, data and logs under `experiments/`, each with its exact command
* counterexample and computation evidence in the ledger

## Exit gate

Checked by `ffi advance`: `experiments/falsification.md` exists without `TODO(ffi)` markers, every
claim id appears in it, and `ffi check` passes.

Judgement: the strongest claim was attacked with the strongest available tool; every number can be
reproduced by a recorded command.

## Common failure modes (from the worked example)

* **Trusting small-n data.** Random 3-CNF at density 8 showed a strong backdoor of about 2 up to
  n = 22, while a theorem guarantees linear growth. The data alone would have suggested the
  opposite of the truth.
* **Calling exhaustive search a proof.** The ladder formula was verified exactly for k ≤ 16 (later
  k ≤ 34) and stayed a conjecture until a written proof existed.
* **Matching less than you claim.** The SAT/UNSAT "twins" matched only sign-blind
  Weisfeiler–Leman colours; an external reviewer showed one round of sign-aware refinement separates
  them. State precisely which invariants a construction matches.
* **One implementation checking itself.** Always cross-check a fast solver against a brute-force
  reference written separately.
