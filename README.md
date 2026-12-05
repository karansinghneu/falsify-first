# falsify-first

A research workflow that takes a vague idea written in plain English and drives an AI agent, or
a plain chat model, or you, through a falsification-first investigation:

1. make the idea precise,
2. map the literature,
3. try hard to break it,
4. prove only what survives,
5. have it independently audited,
6. write an honest report,
7. publish it and establish priority.

It works with Claude Code, OpenAI Codex CLI, Gemini CLI, Cursor, GitHub Copilot's agent, Aider,
or any chat model with no tools. It needs no particular vendor, model or API.

Version 0.1.0. Status: early; see [Limitations](#limitations).

## Why falsification-first

Systems that "do science with AI" are usually built to produce results. This one is built to
**kill ideas quickly and honestly**, and to keep a strict ledger of what each claim's status
actually is. Most vague ideas, once made precise, turn out to be ill-posed, already known, or
false. Finding that out in an afternoon is a good outcome. What survives is labelled exactly:
proved, cited, empirical, conjecture, incomplete or refuted, and a linter checks that the
labels are backed by the right kind of evidence.

The design comes from one real investigation (the worked example below), in which:

* the literal idea was ill-posed (the quantity was 0 for every input) and had to be made relative
  to an inference engine;
* once precise, it reduced to known notions, so the literature step had to catch a rediscovery;
* exhaustive small-case computation suggested conjectures, and one of them looked true up to the
  largest size computed while a theorem says the opposite holds asymptotically;
* an external adversarial reviewer found six real errors after the author's own tests passed;
* the independent re-implementation shared no code with the original;
* corrections were dated and kept visible, and publication came last.

## How it fits together

```
protocol/      Plain Markdown, the source of truth: rules.md, claim-status.md, one file per stage.
ffi/           A small CLI (Python standard library only): the ledger, the linter, the stage gates.
AGENTS.md      Instructions any coding agent reads. CLAUDE.md and GEMINI.md point to it.
skills/        One Agent Skill per stage plus an orchestrator (open SKILL.md format).
.claude-plugin/, agents/   Claude Code plugin packaging and an auditor subagent.
adapters/      Cursor rule, Copilot instructions, a generic system prompt.
examples/      A real worked example (decisive-sat).
```

Every adapter points at `protocol/` rather than copying it. The CLI keeps the state:

* `claims.json`: every claim with its status, evidence and dated history, plus dated corrections;
* `stage.json`: the current stage.

`ffi advance` refuses to leave a stage until its exit gate passes, and `ffi check` fails when, for
example, a claim marked `proved` has no proof file, a `cited` claim has no theorem number, an
`empirical` claim has no reproducible command, a claim was audited only by its own author, or the
report calls a conjecture a theorem.

## The stages

| # | stage | output | exit gate (checked by `ffi advance`) |
|---|---|---|---|
| 1 | [formalize](protocol/01-formalize.md) | `formalization/definitions.md`, claims | file filled in; at least one claim |
| 2 | [literature](protocol/02-literature.md) | `literature/map.md` | file filled in; every claim's novelty set |
| 3 | [falsify](protocol/03-falsify.md) | `experiments/` | every claim attacked in `falsification.md`; `ffi check` passes |
| 4 | [prove](protocol/04-prove.md) | `proofs/` | `ffi check` passes |
| 5 | [audit](protocol/05-audit.md) | `audit/` | every proved/empirical claim independently audited |
| 6 | [report](protocol/06-report.md) | `report/REPORT.md`, `claims_table.md` | "What we could not verify" section; check passes |
| 7 | [publish](protocol/07-publish.md) | `report/PUBLICATION.md` | checklist filled in |

Global rules: [protocol/rules.md](protocol/rules.md). Statuses and their evidence requirements:
[protocol/claim-status.md](protocol/claim-status.md).

## Quickstart (5 minutes)

You need Python 3.9 or newer. There are no other dependencies.

```bash
git clone https://github.com/karansinghneu/falsify-first   # planned public location
cd falsify-first
python3 -m pip install .        # optional: gives you the `ffi` command
# or, without installing:  ./bin/ffi ...   or   python3 -m ffi ...
python3 -m unittest             # 52 tests
```

### (a) Claude Code

Inside Claude Code:

```
/plugin marketplace add karansinghneu/falsify-first
/plugin install falsify-first@falsify-first
```

(Before the repository is public, use the local path instead:
`/plugin marketplace add /path/to/falsify-first`.)

Then describe your idea and ask Claude to investigate it with falsify-first. The plugin provides
the `falsify-first` orchestrator skill, one skill per stage (`ff-formalize` … `ff-publish`) and an
`auditor` subagent. The plugin does not put `ffi` on your PATH; install it with pip as above, or
the skills will call `<plugin root>/bin/ffi`.

### (b) Codex CLI, Gemini CLI, Cursor, Copilot, Aider

These agents read `AGENTS.md` (Gemini CLI reads `GEMINI.md`, which points to it). Start the agent
in this repository, or copy `AGENTS.md` into your project, and say:

> Investigate this idea with falsify-first: "<your idea>".

For Cursor, copy `adapters/cursor/falsify-first.mdc` to `.cursor/rules/`. For Copilot, copy
`adapters/copilot/copilot-instructions.md` to `.github/copilot-instructions.md`. For Aider, pass
the file explicitly: `aider --read AGENTS.md`.

### (c) Any chat model, no tools

```bash
ffi init "Every even number above 2 is a sum of two primes in at least log n ways" --author me
cd every-even-number-above-2-is-a-sum-of-two-primes
ffi prompt | pbcopy        # or save to a file; paste it into any chat model
```

`ffi prompt` prints the rules, the status definitions, the current stage's protocol, the idea and
the ledger in one self-contained message. The model answers with the stage's files and a block of
`ffi` commands; you save the files, run the commands, then `ffi check` and `ffi advance`. Use
`adapters/generic/system-prompt.md` as the system prompt if you call a model through an API.

### Commands

```
ffi init "<idea>" [--path DIR] [--author ID]    start an investigation
ffi stage                                       current stage, protocol file, gate status
ffi advance                                     next stage, only if the gate passes
ffi claim add|update|evidence|show|list         the ledger
ffi correct "<text>" [--claim ID]               a dated correction
ffi check [--audit]                             lint ledger and report (exit 1 on failure)
ffi brief                                       audit/BRIEF.md for an independent auditor
ffi report                                      report/claims_table.md with status badges
ffi prompt [stage]                              self-contained prompt for any chat model
ffi protocol [name]                             print a protocol file
```

Use `-C <dir>` to point at an investigation from elsewhere.

### Audits across models

At the audit stage, `ffi brief` writes a brief for a fresh session. Run it on a **different model
from the author**, for example author on Claude and auditor on Codex or Gemini, or the reverse.
Record the result with `ffi claim evidence <ID> --kind audit --by "<auditor>" --independent
--verdict <class>`. The linter rejects audits by the claim's own author and audits not marked
independent (for example, re-running the author's tests).

## Worked example

[`examples/decisive-sat/`](examples/decisive-sat/) reconstructs 12 claims from
"Decisive Information in SAT: A Falsification-First Investigation of K(F)"
([report](https://github.com/karansinghneu/decisive-sat/blob/main/REPORT.md),
[repository](https://github.com/karansinghneu/decisive-sat),
DOI [10.5281/zenodo.24708367](https://doi.org/10.5281/zenodo.24708367)): the ill-posed literal
idea, the refuted strong hypothesis, the rediscovered notions, the proved theorems, the claims an
external review downgraded, and an open problem. `ffi check` passes on it, and
`ffi advance` refuses to leave the audit stage, because several proved claims, including the
ladder theorem C1, have not had an independent reader. That is the honest state of the real
project.

## Limitations

* **Tested on one real investigation so far**, in theoretical computer science, and that ledger
  was reconstructed after the fact. Other fields (empirical science, statistics) will need changes
  to the stages.
* **The ledger enforces bookkeeping, not truth.** `ffi check` can confirm that a proof file
  exists, that a citation names a theorem, and that an auditor is not the author. It cannot tell
  whether the proof is right, the citation applies, or the audit was careful. Agents can still be
  wrong, and can be confidently wrong. (In our own smoke test, a toy claim was accepted as `empirical` with a
  log that actually showed violations; only reading the output catches that.)
* **The report scan is simple.** It looks for a claim id and words like "Theorem" or "proved" on
  the same line. It can miss things and can flag correct text (use `ffi: ignore` on that line).
* **Outside human and expert review remains essential.** A different model is a better auditor
  than the same one, but not a substitute for a person who knows the field.
* Gates check that required files are filled in and consistent; they do not judge quality.
* Adapter compatibility: the Claude Code plugin manifests pass `claude plugin validate`. The
  AGENTS.md, Cursor, Copilot and Aider adapters follow those tools' documented conventions but have
  not been tested inside each tool.

## Roadmap

* An MCP server exposing the ledger (read claims, add evidence, run checks) so agents can use it
  without a shell. Planned; not built yet.
* More worked examples, including a fully forward (not reconstructed) investigation.
* Field-specific stage variants (empirical studies, data analysis).
* Optional hashing of evidence files so later edits to a proof are detected.

## License

MIT. Copyright (c) 2026 Karan Singh. See [LICENSE](LICENSE).
