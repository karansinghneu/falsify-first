# Stage 4: Prove

## Goal

Write complete proofs for the claims that survived falsification, and label everything else
honestly: cited, empirical, conjecture or incomplete.

## Inputs

* the ledger, `experiments/`, `literature/map.md`

## Procedure

1. **Pick surviving claims** worth proving: the cleanest, most general statements the data support.
2. **State hypotheses explicitly**, including implicit ones the code assumed (no self-loops,
   connectedness, degree-0 conventions, minimality, unsatisfiability).
3. **Write the proof** in `proofs/<ID>.md`: conventions, lemmas, then the theorem; no "clearly" for
   any step a reader could not check in a minute. Cite external results with theorem numbers.
4. **Test the proof against the data.** Every intermediate lemma that can be checked by computation
   should be; a lemma that fails on a small case means the proof is wrong. These checks are
   evidence for the proof, not part of it.
5. **Check edge cases**: empty, single element, disconnected, boundary parameters, the smallest
   case where each bound is tight.
6. **Update the ledger**: add `proof` evidence, then `ffi claim update <ID> --status proved
   --reason ...`. If a step depends on a result you could not fully check, use `incomplete` and say
   which step. If the proof was written by someone other than the claim's original author (for
   example during an audit), record who wrote it in the note.
7. **Leave conjectures as conjectures**, with the evidence for them, and say what would settle them.

## Outputs

* `proofs/<ID>.md` for every `proved` claim
* updated statuses and evidence in the ledger

## Exit gate

Checked by `ffi advance`: `ffi check` passes (every `proved` claim has a proof file or URL, every
`cited` claim a numbered citation, every `empirical` claim a reproducible computation).

Judgement: you would be comfortable sending each proof to an expert in the field.

## Common failure modes (from the worked example)

* **Implicit hypotheses.** The Tseitin theorem needed "no self-loops" and a degree-0 convention,
  both implicit in the code. They were stated only two months after the first report, one of them
  after an external review.
* **A bound stated for the wrong objects.** A leaf bound for backdoor trees holds only for
  *minimum* backdoors; a binary-search bound needed unsatisfiability. An external reviewer caught both.
* **Sketches presented as proofs.** A proof sketch was later replaced by a full proof; until then it
  should have been labelled as a sketch.
* **Weak bounds left standing.** A proved lower bound turned out to be about half the true value;
  it was marked as superseded when the exact formula was proved, not deleted.
