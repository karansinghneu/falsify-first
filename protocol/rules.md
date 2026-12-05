# Global rules

These rules apply at every stage, to every agent, model and human working on an investigation.
They are short on purpose. When a stage file and this file disagree, this file wins.

1. **Falsify first.** Your first job with any claim is to try to break it: look for a trivial
   reading, a degenerate case, a counterexample, or an existing name for it. Only what survives a
   serious attack is worth proving. Killing an idea quickly and honestly is a good outcome.

2. **Computational evidence is never a proof.** Exhaustive search on small cases, random tests and
   large-scale experiments can refute a claim or suggest a conjecture. They cannot prove a general
   statement. Small cases can also hide asymptotic behaviour completely.

3. **A conjecture is never a theorem.** Do not write "Theorem", "Lemma", "proved" or "we show" for a
   claim whose ledger status is not `proved` (or `cited`, for a theorem someone else proved).
   `ffi check` scans report/ for this.

4. **Cite primary sources precisely.** Give author, year, and the theorem, definition, section or
   page number, with its exact hypotheses. A survey or a blog post is not a primary source. If you
   relied on a title or abstract without reading the result, say so.

5. **Independent verification never reuses the author's code or proofs.** An auditor re-implements
   from the definitions, preferably with a different algorithm, and writes their own proof checks.
   Re-running the author's tests is a reproducibility check, not an independent verification.

6. **Outside review is a stage, not an option.** Every `proved` and `empirical` claim needs an
   independent audit by someone other than its author, preferably a different model, and for
   claims that matter, a human expert.

7. **Date every correction and keep it visible.** Never silently rewrite a claim. Status changes
   are recorded with a date and a reason (`ffi claim update ... --reason`). Reports carry a dated
   corrections block at the top.

8. **State what you could not verify.** Every report has a section "What we could not verify":
   sources not accessed, computations that timed out, proof steps nobody else has read, searches
   that were rate-limited. A negative literature search is not proof of novelty.

9. **The ledger is the record.** A claim exists only if it is in claims.json. Its status is what
   the ledger says, not what the prose says. Keep them in sync with `ffi report` and `ffi check`.

10. **Bookkeeping is not truth.** `ffi check` verifies that the right kinds of evidence exist and
    are labelled correctly. It cannot tell whether a proof is right. Only careful reading can.
