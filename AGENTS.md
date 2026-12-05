# AGENTS.md: running a falsify-first investigation

This file is for any coding agent (Codex CLI, Gemini CLI, Cursor, GitHub Copilot agent, Aider,
Claude Code, and others). It tells you how to drive a falsification-first investigation with the
`ffi` command-line tool. The rules and stage procedures live in `protocol/`; read them there and
do not rely on a paraphrase.

## When to use this

The user gives you a research idea in plain English and wants to know whether it holds up. Your
job is to make it precise, find out whether it is already known, try hard to break it, prove only
what survives, get it independently audited, and report honestly. Killing the idea quickly is a
good outcome.

## Setup

The CLI is standard-library Python (3.9 or newer). Use whichever works:

```bash
ffi --version                                   # if installed (pip install .)
python3 -m ffi --version                        # from the repository root
/path/to/falsify-first/bin/ffi --version        # from anywhere, no install
```

If `python3` is old or broken on the machine, use `/usr/bin/env python3` or a full path.

## The loop

1. `ffi init "<the user's idea, verbatim>" --author "<your tool/model id>"` creates the folder.
2. Repeat until done:
   * `ffi stage` shows the current stage, its protocol file and what blocks its exit gate.
   * Read `protocol/rules.md`, `protocol/claim-status.md` (once) and the stage file
     (e.g. `protocol/03-falsify.md`, or `ffi protocol falsify`).
   * Do the stage's procedure. Write outputs at the exact paths the stage file names.
   * Record claims and evidence in the ledger (commands below). Never edit claims.json by hand.
   * `ffi check`, then `ffi advance`. If `advance` refuses, fix what it prints. Do not bypass it.
3. At the audit stage, run `ffi brief` and hand `audit/BRIEF.md` to a **fresh session of a
   different model** (or a human). Do not audit your own claims.

## Ledger commands

```bash
ffi claim add "<one precise, falsifiable sentence>" --id C1
ffi claim evidence C1 --kind proof --locator proofs/C1.md
ffi claim evidence C1 --kind computation --locator experiments/search.py --command "python3 experiments/search.py 12"
ffi claim evidence C1 --kind citation --locator "Author 2003, Thm 2.4"
ffi claim evidence C1 --kind counterexample --locator experiments/C1_cx.md
ffi claim update C1 --status refuted --reason "counterexample at n = 7"   # refused without the evidence
ffi claim update C1 --novelty known                                       # literature stage
ffi claim list ; ffi claim show C1
ffi correct "what changed and why" --claim C1                             # dated correction
ffi report                                                                # report/claims_table.md
```

Statuses: `proved`, `cited`, `empirical`, `conjecture`, `incomplete`, `refuted`. Their evidence
requirements are in `protocol/claim-status.md`.

## Hard rules (full list in protocol/rules.md)

* Falsify first. Try to break every claim before trying to prove it.
* Computation is never a proof. A conjecture is never a theorem.
* Cite primary sources with theorem numbers. Say when you could not read a source.
* Independent verification never reuses the author's code. You never audit your own work.
* Date every correction; never silently rewrite a claim.
* State what you could not verify.

## No shell?

`ffi prompt <stage>` prints a self-contained prompt (rules, statuses, stage protocol, ledger) that
works in any chat model. The model replies with files and a block of `ffi` commands for a human to
run.
