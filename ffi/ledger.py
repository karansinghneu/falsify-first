"""Investigation folder, claim ledger (claims.json) and stage state (stage.json)."""

from __future__ import annotations

import datetime
import json
import os
import re
from pathlib import Path

SCHEMA = "falsify-first/ledger@1"

STAGES = ["formalize", "literature", "falsify", "prove", "audit", "report", "publish"]
DONE = "done"

STATUSES = ["conjecture", "proved", "cited", "empirical", "incomplete", "refuted"]
EVIDENCE_KINDS = ["proof", "computation", "citation", "counterexample", "audit"]
NOVELTY = ["unchecked", "known", "partly-known", "not-found", "n/a"]
# The five audit classes (claim-status.md). "conjecture" is not a verdict.
VERDICTS = ["proved", "cited", "empirical", "incomplete", "refuted"]

SUBDIRS = ["formalization", "literature", "experiments", "proofs", "audit", "report"]

ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class FfiError(Exception):
    """A user-facing error; the CLI prints the message and exits with status 2."""


def today() -> str:
    # FFI_TODAY lets tests and reconstructions pin the date.
    return os.environ.get("FFI_TODAY") or datetime.date.today().isoformat()


def protocol_dir() -> Path:
    """Locate protocol/: env override, installed copy, or the repository checkout."""
    env = os.environ.get("FFI_PROTOCOL")
    candidates = [Path(env)] if env else []
    here = Path(__file__).resolve().parent
    candidates += [here / "protocol", here.parent / "protocol"]
    for c in candidates:
        if (c / "rules.md").is_file():
            return c
    raise FfiError("cannot find the protocol/ directory; set FFI_PROTOCOL to its path")


def protocol_file(stage: str) -> Path:
    return protocol_dir() / f"{STAGES.index(stage) + 1:02d}-{stage}.md"


def find_root(start: Path | None = None) -> Path:
    """Walk up from `start` to the folder holding claims.json and stage.json."""
    p = (start or Path.cwd()).resolve()
    for d in [p, *p.parents]:
        if (d / "claims.json").is_file() and (d / "stage.json").is_file():
            return d
    raise FfiError(
        f"no investigation found at or above {p} (looked for claims.json + stage.json); "
        "run `ffi init` or pass -C <dir>"
    )


def slugify(text: str, limit: int = 48) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (s[:limit].rstrip("-")) or "investigation"


def _read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise FfiError(f"{path} is not valid JSON: {e}") from None


def _write_json(path: Path, data: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def load_ledger(root: Path) -> dict:
    return _read_json(root / "claims.json")


def save_ledger(root: Path, ledger: dict) -> None:
    _write_json(root / "claims.json", ledger)


def load_stage(root: Path) -> dict:
    return _read_json(root / "stage.json")


def save_stage(root: Path, state: dict) -> None:
    _write_json(root / "stage.json", state)


def get_claim(ledger: dict, claim_id: str) -> dict:
    for c in ledger.get("claims", []):
        if c.get("id") == claim_id:
            return c
    raise FfiError(f"no claim with id {claim_id!r}")


def next_claim_id(ledger: dict) -> str:
    used = {c.get("id") for c in ledger.get("claims", [])}
    n = 1
    while f"C{n}" in used:
        n += 1
    return f"C{n}"


def new_claim(ledger: dict, statement: str, claim_id: str | None, author: str | None,
              novelty: str = "unchecked") -> dict:
    claim_id = claim_id or next_claim_id(ledger)
    if not ID_RE.match(claim_id):
        raise FfiError(f"bad claim id {claim_id!r}: use letters, digits, '.', '_' or '-', starting with a letter")
    if any(c.get("id") == claim_id for c in ledger.get("claims", [])):
        raise FfiError(f"claim id {claim_id!r} already exists")
    if novelty not in NOVELTY:
        raise FfiError(f"novelty must be one of {', '.join(NOVELTY)}")
    if not statement.strip():
        raise FfiError("the claim statement is empty")
    d = today()
    claim = {
        "id": claim_id,
        "statement": statement.strip(),
        "status": "conjecture",
        "author": author or ledger.get("author", "author"),
        "novelty": novelty,
        "created": d,
        "evidence": [],
        "history": [{"date": d, "from": None, "to": "conjecture", "reason": "claim registered"}],
    }
    ledger.setdefault("claims", []).append(claim)
    return claim


def make_evidence(kind: str, locator: str, command: str | None = None, note: str | None = None,
                  by: str | None = None, independent: bool = False, verdict: str | None = None) -> dict:
    if kind not in EVIDENCE_KINDS:
        raise FfiError(f"evidence kind must be one of {', '.join(EVIDENCE_KINDS)}")
    if not (locator or "").strip():
        raise FfiError("evidence needs a locator (file path, URL, or citation with theorem/page)")
    ev = {"kind": kind, "locator": locator.strip(), "date": today()}
    if command:
        ev["command"] = command
    if note:
        ev["note"] = note
    if by:
        ev["by"] = by
    if kind == "audit":
        if verdict not in VERDICTS:
            raise FfiError(f"an audit entry needs --verdict, one of {', '.join(VERDICTS)}")
        if not by:
            raise FfiError("an audit entry needs --by <auditor id> (e.g. 'codex/gpt-5, fresh session')")
        ev["independent"] = bool(independent)
        ev["verdict"] = verdict
    return ev


def init_investigation(target: Path, idea: str, author: str, title: str | None = None) -> Path:
    from . import templates  # local import keeps ledger.py dependency-free

    if target.exists() and any(target.iterdir()):
        raise FfiError(f"{target} exists and is not empty")
    target.mkdir(parents=True, exist_ok=True)
    d = today()
    title = title or (idea.strip().splitlines()[0][:80] if idea.strip() else "Untitled investigation")
    (target / "idea.md").write_text(templates.idea_md(title, idea, d), encoding="utf-8")
    save_ledger(target, {"schema": SCHEMA, "title": title, "author": author, "created": d,
                         "claims": [], "corrections": []})
    save_stage(target, {"stage": STAGES[0], "history": [{"stage": STAGES[0], "date": d,
                                                          "note": "investigation created"}]})
    for sub in SUBDIRS:
        (target / sub).mkdir(exist_ok=True)
    for rel, text in templates.stage_templates(title).items():
        (target / rel).write_text(text, encoding="utf-8")
    return target
