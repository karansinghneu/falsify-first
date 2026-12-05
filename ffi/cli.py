"""Command-line interface. Standard library only.

Exit codes: 0 success, 1 a check or gate failed, 2 usage or input error.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

from . import __version__
from .checks import gate_problems, run_check, status_problems
from .ledger import (DONE, EVIDENCE_KINDS, NOVELTY, STAGES, STATUSES, VERDICTS, FfiError, find_root,
                     get_claim, init_investigation, load_ledger, load_stage, make_evidence, new_claim,
                     protocol_dir, protocol_file, save_ledger, save_stage, slugify, today)
from . import templates

SUPPORTED = ("proved", "cited", "empirical")


def _root(args) -> Path:
    return find_root(Path(args.dir) if args.dir else None)


def _stage_name(root: Path) -> str:
    return load_stage(root).get("stage", STAGES[0])


def _goal(stage: str) -> str:
    """First paragraph under '## Goal' in the stage protocol."""
    text = protocol_file(stage).read_text(encoding="utf-8")
    if "## Goal" not in text:
        return ""
    body = text.split("## Goal", 1)[1].strip().split("\n\n", 1)[0]
    return " ".join(body.split())


# ---------------------------------------------------------------- commands

def cmd_init(args) -> int:
    target = Path(args.path) if args.path else Path.cwd() / slugify(args.idea)
    author = args.author or os.environ.get("FFI_AUTHOR") or "author"
    root = init_investigation(target, args.idea, author, args.title)
    print(f"Created investigation in {root}")
    print(f"Author id: {author!r} (auditors must use a different id).")
    print(f"Stage 1/{len(STAGES)}: formalize. Read {protocol_file('formalize')}")
    print("Next: fill formalization/definitions.md, register claims with `ffi claim add`, then `ffi advance`.")
    return 0


def cmd_claim_add(args) -> int:
    root = _root(args)
    ledger = load_ledger(root)
    c = new_claim(ledger, args.statement, args.id, args.author, args.novelty)
    save_ledger(root, ledger)
    print(f"Added {c['id']} [conjecture]: {c['statement']}")
    return 0


def cmd_claim_update(args) -> int:
    root = _root(args)
    ledger = load_ledger(root)
    c = get_claim(ledger, args.id)
    if not (args.status or args.statement or args.novelty):
        raise FfiError("nothing to update: give --status, --statement or --novelty")
    if (args.status or args.statement) and not (args.reason or "").strip():
        raise FfiError("changing a status or statement needs --reason (it is kept in the dated history)")
    d = today()
    old = c["status"]
    if args.novelty:
        if args.novelty not in NOVELTY:
            raise FfiError(f"novelty must be one of {', '.join(NOVELTY)}")
        c["novelty"] = args.novelty
    if args.statement:
        prev = c["statement"]
        c["statement"] = args.statement.strip()
        c["history"].append({"date": d, "from": old, "to": old, "reason": f"statement changed: {args.reason}",
                             "previous_statement": prev})
        if old in SUPPORTED:
            ledger.setdefault("corrections", []).append(
                {"date": d, "claims": [c["id"]], "text": f"statement of {c['id']} changed: {args.reason}"})
    if args.status and args.status != old:
        probs = status_problems(root, c, args.status)
        if probs:
            print(f"Refused: {c['id']} cannot be marked {args.status!r}:", file=sys.stderr)
            for p in probs:
                print(f"  - {p}", file=sys.stderr)
            print("Add the evidence first with `ffi claim evidence`.", file=sys.stderr)
            return 1
        entry = {"date": d, "from": old, "to": args.status, "reason": args.reason}
        if args.by:
            entry["by"] = args.by
        c["history"].append(entry)
        c["status"] = args.status
        if old in SUPPORTED and args.status not in SUPPORTED:
            ledger.setdefault("corrections", []).append(
                {"date": d, "claims": [c["id"]], "text": f"{c['id']} downgraded {old} → {args.status}: {args.reason}"})
    save_ledger(root, ledger)
    print(f"{c['id']} [{c['status']}, novelty {c['novelty']}]: {c['statement']}")
    return 0


def cmd_claim_evidence(args) -> int:
    root = _root(args)
    ledger = load_ledger(root)
    c = get_claim(ledger, args.id)
    ev = make_evidence(args.kind, args.locator, args.command, args.note, args.by, args.independent, args.verdict)
    c["evidence"].append(ev)
    save_ledger(root, ledger)
    print(f"{c['id']}: added {args.kind} evidence ({args.locator})")
    if args.kind == "audit" and ev["verdict"] != c["status"]:
        print(f"Note: audit verdict {ev['verdict']!r} differs from ledger status {c['status']!r}; "
              "resolve it with a dated `ffi claim update`.")
    return 0


def cmd_claim_show(args) -> int:
    c = get_claim(load_ledger(_root(args)), args.id)
    if args.json:
        print(json.dumps(c, indent=2, ensure_ascii=False))
        return 0
    print(f"{c['id']}  [{c['status']}]  novelty: {c.get('novelty')}  author: {c.get('author')}")
    print(f"  {c['statement']}")
    print("  evidence:")
    for e in c.get("evidence", []) or [{}]:
        if not e:
            print("    (none)")
            continue
        extra = "".join(f"\n      {k}: {e[k]}" for k in ("command", "note", "by", "independent", "verdict") if k in e)
        print(f"    - {e['date']} {e['kind']}: {e['locator']}{extra}")
    print("  history:")
    for h in c.get("history", []):
        print(f"    - {h['date']}: {h.get('from') or '-'} -> {h['to']}: {h.get('reason', '')}")
    return 0


def cmd_claim_list(args) -> int:
    root = _root(args)
    ledger = load_ledger(root)
    claims = [c for c in ledger.get("claims", []) if not args.status or c["status"] == args.status]
    if not claims:
        print("(no claims)")
    w = max([len(c["id"]) for c in claims] + [2])
    for c in claims:
        print(f"{c['id']:<{w}}  {c['status']:<10}  {c['statement']}")
    return 0


def cmd_correct(args) -> int:
    root = _root(args)
    ledger = load_ledger(root)
    for cid in args.claim or []:
        get_claim(ledger, cid)
    ledger.setdefault("corrections", []).append({"date": today(), "claims": args.claim or [], "text": args.text})
    save_ledger(root, ledger)
    print(f"Recorded correction dated {today()}.")
    return 0


def _print_gate(root: Path, stage: str) -> list[str]:
    probs = gate_problems(root, stage)
    if probs:
        print(f"Gate to leave '{stage}': NOT passed")
        for p in probs:
            print(f"  - {p}")
    else:
        print(f"Gate to leave '{stage}': passed")
    return probs


def cmd_stage(args) -> int:
    root = _root(args)
    stage = _stage_name(root)
    if stage == DONE:
        print("All stages complete.")
        return 0
    n = STAGES.index(stage) + 1
    print(f"Investigation: {root}")
    print(f"Stage {n}/{len(STAGES)}: {stage}")
    print(f"Protocol: {protocol_file(stage)}")
    goal = _goal(stage)
    if goal:
        print(f"Goal: {goal}")
    _print_gate(root, stage)
    return 0


def cmd_advance(args) -> int:
    root = _root(args)
    state = load_stage(root)
    stage = state.get("stage")
    if stage == DONE:
        print("Already done.")
        return 0
    probs = gate_problems(root, stage)
    if probs:
        print(f"Refusing to advance: the gate for '{stage}' is not passed.")
        for p in probs:
            print(f"  - {p}")
        print(f"See the exit gate in {protocol_file(stage)}")
        return 1
    i = STAGES.index(stage)
    nxt = STAGES[i + 1] if i + 1 < len(STAGES) else DONE
    state["stage"] = nxt
    state.setdefault("history", []).append({"stage": nxt, "date": today(), "note": args.note or f"left {stage}"})
    save_stage(root, state)
    if nxt == DONE:
        print("Publication stage complete. Investigation marked done.")
    else:
        print(f"Advanced: {stage} -> {nxt}. Read {protocol_file(nxt)}")
    return 0


def cmd_check(args) -> int:
    root = _root(args)
    errors, warnings = run_check(root, enforce_audit=True if args.audit else None)
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    n = len(load_ledger(root).get("claims", []))
    if errors:
        print(f"ffi check: FAILED ({len(errors)} error(s), {len(warnings)} warning(s), {n} claims)")
        return 1
    print(f"ffi check: OK ({n} claims, {len(warnings)} warning(s), stage {_stage_name(root)})")
    return 0


def cmd_brief(args) -> int:
    root = _root(args)
    text = templates.audit_brief(load_ledger(root), root)
    if args.stdout:
        print(text)
        return 0
    out = root / "audit" / "BRIEF.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"Wrote {out}. Give it to a fresh agent, preferably a different model from the author.")
    return 0


def cmd_report(args) -> int:
    root = _root(args)
    text = templates.claims_table(load_ledger(root), _stage_name(root))
    if args.stdout:
        print(text)
        return 0
    out = root / "report" / "claims_table.md"
    out.parent.mkdir(exist_ok=True)
    out.write_text(text, encoding="utf-8")
    print(f"Wrote {out}")
    return 0


def cmd_prompt(args) -> int:
    ledger = idea = None
    stage = args.stage
    try:
        root = _root(args)
    except FfiError:
        root = None
    if root is not None and not args.no_ledger:
        ledger = load_ledger(root)
        if (root / "idea.md").is_file():
            idea = (root / "idea.md").read_text(encoding="utf-8")
        stage = stage or _stage_name(root)
    stage = stage or STAGES[0]
    if stage not in STAGES:
        raise FfiError(f"unknown stage {stage!r}; one of {', '.join(STAGES)}")
    print(templates.chat_prompt(stage, ledger, idea))
    return 0


def cmd_protocol(args) -> int:
    name = args.name
    pdir = protocol_dir()
    if name is None:
        print(f"Protocol directory: {pdir}")
        for p in sorted(pdir.glob("*.md")):
            print(f"  {p.name}")
        return 0
    if name in STAGES:
        path = protocol_file(name)
    else:
        path = pdir / (name if name.endswith(".md") else name + ".md")
    if not path.is_file():
        raise FfiError(f"no protocol file {name!r}; try one of: rules, claim-status, {', '.join(STAGES)}")
    print(path.read_text(encoding="utf-8"))
    return 0


# ---------------------------------------------------------------- parser

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="ffi", description="falsify-first: claim ledger and stage machine "
                                "for falsification-first research. Works with any agent or none.")
    p.add_argument("--version", action="version", version=f"ffi {__version__}")
    p.add_argument("-C", "--dir", help="investigation folder (default: search upward from the current directory)")
    sub = p.add_subparsers(dest="cmd", metavar="command")
    sub.required = True

    s = sub.add_parser("init", help="start an investigation from an idea in plain English")
    s.add_argument("idea")
    s.add_argument("--path", help="folder to create (default: ./<slug of idea>)")
    s.add_argument("--author", help="author id, e.g. 'claude-code/opus' (default: $FFI_AUTHOR or 'author')")
    s.add_argument("--title")
    s.set_defaults(func=cmd_init)

    c = sub.add_parser("claim", help="add, update, show or list claims").add_subparsers(dest="sub", metavar="action")
    c.required = True
    s = c.add_parser("add", help="register a claim (starts as conjecture)")
    s.add_argument("statement")
    s.add_argument("--id")
    s.add_argument("--author")
    s.add_argument("--novelty", default="unchecked", choices=NOVELTY)
    s.set_defaults(func=cmd_claim_add)
    s = c.add_parser("update", help="change status/statement/novelty (dated, with a reason)")
    s.add_argument("id")
    s.add_argument("--status", choices=STATUSES)
    s.add_argument("--statement")
    s.add_argument("--novelty", choices=NOVELTY)
    s.add_argument("--reason")
    s.add_argument("--by", help="who made the change")
    s.set_defaults(func=cmd_claim_update)
    s = c.add_parser("evidence", help="attach evidence to a claim")
    s.add_argument("id")
    s.add_argument("--kind", required=True, choices=EVIDENCE_KINDS)
    s.add_argument("--locator", required=True,
                   help="file path (relative to the investigation), URL, or citation with theorem/page")
    s.add_argument("--command", help="exact command that reproduces a computation")
    s.add_argument("--note")
    s.add_argument("--by", help="who produced it (required for audits)")
    s.add_argument("--independent", action="store_true",
                   help="audit only: the auditor did not reuse the author's code or proofs")
    s.add_argument("--verdict", choices=VERDICTS, help="audit only: the auditor's classification")
    s.set_defaults(func=cmd_claim_evidence)
    s = c.add_parser("show", help="show one claim")
    s.add_argument("id")
    s.add_argument("--json", action="store_true")
    s.set_defaults(func=cmd_claim_show)
    s = c.add_parser("list", help="list claims")
    s.add_argument("--status", choices=STATUSES)
    s.set_defaults(func=cmd_claim_list)

    s = sub.add_parser("correct", help="record a dated correction")
    s.add_argument("text")
    s.add_argument("--claim", action="append", help="claim id affected (repeatable)")
    s.set_defaults(func=cmd_correct)

    sub.add_parser("stage", help="show the current stage, its protocol and its gate").set_defaults(func=cmd_stage)
    s = sub.add_parser("advance", help="move to the next stage if the gate passes")
    s.add_argument("--note")
    s.set_defaults(func=cmd_advance)
    s = sub.add_parser("check", help="lint the ledger and report (nonzero exit on failure)")
    s.add_argument("--audit", action="store_true", help="enforce audit rules regardless of stage")
    s.set_defaults(func=cmd_check)
    s = sub.add_parser("brief", help="write audit/BRIEF.md for an independent auditor")
    s.add_argument("--stdout", action="store_true")
    s.set_defaults(func=cmd_brief)
    s = sub.add_parser("report", help="render the ledger to report/claims_table.md")
    s.add_argument("--stdout", action="store_true")
    s.set_defaults(func=cmd_report)
    s = sub.add_parser("prompt", help="print a self-contained prompt for any chat model")
    s.add_argument("stage", nargs="?", choices=STAGES)
    s.add_argument("--no-ledger", action="store_true", help="do not include the current ledger")
    s.set_defaults(func=cmd_prompt)
    s = sub.add_parser("protocol", help="print a protocol file (rules, claim-status, or a stage)")
    s.add_argument("name", nargs="?")
    s.set_defaults(func=cmd_protocol)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except FfiError as e:
        print(f"ffi: error: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
