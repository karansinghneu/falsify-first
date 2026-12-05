# Claim statuses

Every claim in claims.json has exactly one status. A new claim starts as `conjecture`. A status
changes only through `ffi claim update <ID> --status <S> --reason "<why>"`, which is refused unless
the evidence requirement below is met. Every change is kept, with its date, in the claim's history.
A downgrade from `proved`, `cited` or `empirical` is also logged as a dated correction.

| status | meaning | evidence `ffi check` requires |
|---|---|---|
| `proved` | A complete proof exists, written out in this investigation. | At least one `proof` entry whose locator is an existing file in the investigation (e.g. `proofs/C3.md`) or a URL. Computation alone never qualifies. |
| `cited` | Correct, but depends on a theorem proved elsewhere. | At least one `citation` entry whose locator names a theorem, lemma, definition, section, appendix or page (e.g. `Williams, Gomes, Selman 2003, Def. 2.4`). |
| `empirical` | Supported by computation or experiment only. | At least one `computation` entry with an existing file or URL as locator **and** the exact `--command` that reproduces it. |
| `conjecture` | Believed but not established; includes open problems. | None. Say why you believe it in a note. |
| `incomplete` | An argument exists but has a gap or missing assumption (including a cited result whose hypotheses were not checked). | A reason in the status change saying what is missing. |
| `refuted` | False as stated. | At least one `counterexample` entry whose locator is an existing file or a URL describing the counterexample. |

From the **report** stage on, every `proved` and `empirical` claim also needs an `audit` entry that
is marked `--independent`, has `--by` different from the claim's author, points to an audit report
that exists (file or URL), and whose verdict equals the ledger status. During the audit stage, missing audits are shown as warnings.

## Audit verdicts (the five classes)

An auditor classifies each claim as one of:

1. `proved`: independently proved. The auditor checked every step or wrote their own proof.
2. `cited`: correct but dependent on a cited theorem, whose statement and hypotheses the auditor checked.
3. `empirical`: empirically supported only.
4. `incomplete`: incomplete or missing assumptions.
5. `refuted`: incorrect or refuted.

When the verdict differs from the ledger, `ffi check` fails until the author either changes the
status (dated, with a reason) or gets a further audit.

## Evidence kinds

| kind | locator | other fields |
|---|---|---|
| `proof` | proof file or URL | `note` |
| `computation` | script, data or log file, or URL | `command` (required for `empirical`), `note` |
| `citation` | "Author(s) Year, Thm/Def/§/p. N" | `note` (exact hypotheses) |
| `counterexample` | file or URL describing it | `command` if computed, `note` |
| `audit` | the auditor's report | `by`, `independent`, `verdict`, `note` |

## Novelty field

Each claim also carries `novelty`, set during the literature stage: `known` (already in the
literature, possibly under another name), `partly-known`, `not-found` (a negative search result,
not proof of novelty), or `n/a`. A claim cannot leave the literature stage as `unchecked`.

## Choosing a status honestly

* If you checked something on all graphs up to 10 vertices, it is `empirical`, not `proved`.
* If your proof uses a published theorem you have not read in full, it is `incomplete` until you
  check its exact hypotheses, then `cited`.
* If a proof exists but only its author has read it, it is `proved` with a note such as
  "no external reader yet", and it cannot pass the audit gate until someone else has read it.
* If the literal idea is trivially true or false, that is a claim too, and usually `proved`.
