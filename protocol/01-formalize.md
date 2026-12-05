# Stage 1: Formalize

## Goal

Turn the idea, as stated in plain English, into precise, falsifiable claims, and find out first
whether the literal idea is ill-posed, trivial or degenerate.

## Inputs

* `idea.md` (the idea as first stated; never edited)
* `protocol/rules.md`, `protocol/claim-status.md`

## Procedure

1. **Restate literally.** Write the idea as a mathematical or testable statement, word for word,
   before improving it. Keep the user's words visible next to your symbols.
2. **Hunt for degeneracy.** Ask of the literal statement:
   * Is it trivially true or trivially false for every instance? Try the empty case, the smallest
     cases, and the extreme cases.
   * Does a word like "forced", "inevitable", "information", "complexity" or "structure" hide all of
     the difficulty? Who or what does the forcing?
   * Is it relative to something unstated (an algorithm, an inference engine, a model of
     computation, a distribution of inputs, a measure)?
   * Do different readings (search vs decision, worst case vs typical case, static vs adaptive)
     give different answers?
   If the literal reading collapses, record that as a claim (usually `proved`) and write the proof.
3. **Repair.** Give the smallest family of precise definitions that keeps the intuition, each
   explicitly relative to whatever it depends on. Prefer several precise variants to one vague one.
4. **Write candidate claims.** Each claim is one falsifiable sentence with every symbol defined.
   Include the strongest version of the user's hypothesis, even if you expect it to be false; it
   is the main target of stage 3.
5. **Register every claim** with `ffi claim add "<sentence>" --id <ID>`. Use short, stable ids.
6. **Note the obvious connections** you already suspect (they seed stage 2), but do not judge
   novelty yet.

## Outputs

* `formalization/definitions.md` with sections: literal reading, degeneracy check, precise
  definitions, candidate claims (all `TODO(ffi)` markers removed)
* `proofs/<ID>.md` for any degeneracy result you proved
* claims in `claims.json`

## Exit gate

Checked by `ffi advance`: `formalization/definitions.md` exists without `TODO(ffi)` markers and the
ledger has at least one claim.

Judgement (check it yourself): every symbol is defined; each claim says what it is relative to; the
strongest form of the hypothesis is in the ledger.

## Common failure modes (from the worked example)

* **Taking the literal idea at face value.** In decisive-sat, "the number of variables you must fix
  before the SAT/UNSAT outcome is inevitable" is 0 for every formula: satisfiability of a fixed
  formula is a fixed fact. The idea only made sense relative to an inference engine (no inference,
  unit propagation, Gaussian elimination), and each choice gave a different quantity.
* **Hiding the work in one word.** "All logically forced consequences" means K = 0 everywhere, but
  deciding what is forced is coNP-hard. The word "forced" carried the whole problem.
* **Mixing tasks.** Finding a solution, certifying one, refuting, and deciding have different
  quantifier structure (∃ vs ∀). One number could not treat SAT and UNSAT symmetrically.
* **Dropping the strong hypothesis** because it looks false. Register it anyway; refuting it
  cleanly is a result.
