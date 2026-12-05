# Stage 2: Literature

## Goal

Find out whether each precise claim, or something equivalent, is already known, possibly under a
different name, and record exactly how it differs. Catching a rediscovery here is a success.

## Inputs

* `formalization/definitions.md` and the claims in the ledger

## Procedure

1. **List search terms** for each claim: your own words, then the standard terms of every field the
   definitions touch. Rename your object in the vocabulary of each neighbouring field (e.g. a
   "decisive variable set" may be a backdoor, a certificate, a proof-system measure, a game value).
2. **Search** general web search, arXiv full text, the main publisher and society libraries, DBLP
   and Google Scholar where available. Follow citations both ways from the closest paper.
3. **Read primary sources.** For each close match, read the definition or theorem itself and record
   its number and exact hypotheses. Do not rely on abstracts, surveys or memory. If a paper is not
   accessible, record that.
4. **Build the map**: one row per concept with its primary source, its relation to our claims, and
   the precise difference (quantifiers, hypotheses, measure, direction of a bound).
5. **Answer, per claim: is it already defined or proved?** Set each claim's novelty with
   `ffi claim update <ID> --novelty known|partly-known|not-found|n/a`.
6. **Downgrade or re-status** claims that turn out to be known theorems: mark them `cited` with a
   `citation` evidence entry giving the theorem number.
7. **Keep a search log**: queries, databases, what was read in full, what could not be accessed,
   any rate limits. A negative search result is not proof of novelty, and the log says so.

## Outputs

* `literature/map.md`: close-matches table, per-claim "already defined?" answers, search log
* citation evidence and novelty values in the ledger

## Exit gate

Checked by `ffi advance`: `literature/map.md` exists without `TODO(ffi)` markers and no claim has
novelty `unchecked`.

Judgement: each close match cites a theorem or definition number; the search log names what could
not be accessed.

## Common failure modes (from the worked example)

* **Not noticing a rediscovery.** Once made precise, decisive-sat's K was exactly the strong
  backdoor of Williams, Gomes and Selman (2003, Def. 2.4), and its adaptive, propagation-free
  version was resolution depth (tree-like resolution, Lovász et al. 1995). The executive summary
  had to lead with "this already exists".
* **Searching only your own vocabulary.** The game value `g_edgeless` turned out to be the
  edge-ranking number of the graph, found only by searching graph-parameter literature.
* **Overclaiming from a negative search.** The prior-art check was explicitly labelled "a negative
  search result, not proof of novelty", with its coverage gaps listed.
* **Citing a result you have not read.** An NP-hardness corollary rested on a paper whose full text
  was never accessed; it had to be restated as conditional.
* **Missing partial prior credit.** An upper bound believed new was implied by two published
  theorems; it had to be credited to them.
