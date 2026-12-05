"""The linter (`ffi check`) and the stage gates (`ffi advance`).

The checks enforce bookkeeping, not truth: a proof file can exist and still be wrong.
"""

from __future__ import annotations

import re
from pathlib import Path

from .ledger import (DATE_RE, EVIDENCE_KINDS, ID_RE, NOVELTY, STAGES, STATUSES, VERDICTS,
                     load_ledger, load_stage)

TODO_MARK = "TODO(ffi)"

CITATION_RE = re.compile(
    r"(§\s*\d|\bappendix\b|\b(?:thm|theorem|lemma|lem|prop|proposition|cor|corollary|def|definition|"
    r"eq|equation|sec|section|ch|chapter|table|fig|figure|p|pp|page|pages|algorithm|alg)\.?\s*[A-Za-z]?\d)",
    re.IGNORECASE,
)
THEOREM_WORDS_RE = re.compile(r"\b(theorem|lemma|corollary|proposition|proved|proven|q\.e\.d)\b", re.IGNORECASE)
NEGATION_RE = re.compile(
    r"\b(not\s+(yet\s+)?(been\s+)?(proved|proven|a\s+theorem)|unproved|unproven|refuted|disproved|no\s+proof)\b",
    re.IGNORECASE,
)
IGNORE_MARK = "ffi: ignore"
GENERATED_REPORT_FILES = {"claims_table.md"}


def is_url(locator: str) -> bool:
    return locator.startswith("http://") or locator.startswith("https://")


def local_path(root: Path, locator: str) -> Path:
    """A locator may carry an anchor (#sec) or a line suffix (:12); strip them for existence checks."""
    loc = locator.split("#", 1)[0]
    loc = re.sub(r":\d+(-\d+)?$", "", loc)
    p = Path(loc)
    return p if p.is_absolute() else root / p


def _locator_problem(root: Path, ev: dict) -> str | None:
    loc = ev.get("locator", "")
    if is_url(loc):
        return None
    if not local_path(root, loc).exists():
        return f"{ev.get('kind')} file not found: {loc}"
    return None


def status_problems(root: Path, claim: dict, status: str | None = None) -> list[str]:
    """Why `claim` does not (yet) meet the evidence requirement of `status` (claim-status.md)."""
    status = status or claim.get("status")
    evs = claim.get("evidence", [])
    of = lambda kind: [e for e in evs if e.get("kind") == kind]  # noqa: E731
    probs: list[str] = []
    if status == "proved":
        proofs = of("proof")
        if not proofs:
            probs.append("proved needs a proof evidence entry (kind=proof) pointing to a proof file or URL; "
                         "computation alone is never a proof")
        elif all(_locator_problem(root, e) for e in proofs):
            probs.extend(_locator_problem(root, e) for e in proofs)
    elif status == "cited":
        cites = of("citation")
        if not cites:
            probs.append("cited needs a citation evidence entry (kind=citation)")
        elif not any(CITATION_RE.search(e.get("locator", "")) for e in cites):
            probs.append("cited needs a citation whose locator names a theorem/lemma/section/page "
                         "(e.g. 'Galesi et al. 2020, Thm 10')")
    elif status == "empirical":
        comps = of("computation")
        if not comps:
            probs.append("empirical needs a computation evidence entry (kind=computation)")
        else:
            ok = [e for e in comps if (e.get("command") or "").strip() and not _locator_problem(root, e)]
            if not ok:
                for e in comps:
                    if not (e.get("command") or "").strip():
                        probs.append(f"computation {e.get('locator')} has no command to reproduce it")
                    lp = _locator_problem(root, e)
                    if lp:
                        probs.append(lp)
    elif status == "refuted":
        ces = of("counterexample")
        if not ces:
            probs.append("refuted needs a counterexample evidence entry (kind=counterexample)")
        elif all(_locator_problem(root, e) for e in ces):
            probs.extend(_locator_problem(root, e) for e in ces)
    elif status == "incomplete":
        last = (claim.get("history") or [{}])[-1]
        if last.get("to") == "incomplete" and not (last.get("reason") or "").strip():
            probs.append("incomplete needs a reason saying what is missing")
    return probs


def audit_problems(root: Path, claim: dict) -> list[str]:
    """Each proved/empirical claim needs an independent audit by someone other than its author,
    whose report exists (a local file or a URL)."""
    if claim.get("status") not in ("proved", "empirical"):
        return []
    author = (claim.get("author") or "").strip().lower()
    audits = [e for e in claim.get("evidence", []) if e.get("kind") == "audit"]
    good = [e for e in audits if e.get("independent") and (e.get("by") or "").strip()
            and (e.get("by") or "").strip().lower() != author]
    missing = [e for e in good if _locator_problem(root, e)]
    good = [e for e in good if e not in missing]
    if not good and missing:
        return [f"needs an independent audit (audit report not found: {missing[-1].get('locator')})"]
    if not good:
        why = "no audit entry" if not audits else (
            "audit entries exist but none is marked independent by someone other than the author "
            f"({claim.get('author')!r})")
        return [f"needs an independent audit ({why})"]
    verdict = good[-1].get("verdict")
    if verdict != claim.get("status"):
        return [f"latest independent audit says {verdict!r} but the ledger says {claim.get('status')!r}; "
                "update the status or record a new audit"]
    return []


def schema_problems(ledger: dict) -> list[str]:
    probs = []
    seen = set()
    for i, c in enumerate(ledger.get("claims", [])):
        cid = c.get("id")
        where = f"claim {cid or '#' + str(i)}"
        if not cid or not ID_RE.match(str(cid)):
            probs.append(f"{where}: missing or bad id")
        if cid in seen:
            probs.append(f"{where}: duplicate id")
        seen.add(cid)
        if not (c.get("statement") or "").strip():
            probs.append(f"{where}: empty statement")
        if c.get("status") not in STATUSES:
            probs.append(f"{where}: unknown status {c.get('status')!r}")
        if c.get("novelty", "unchecked") not in NOVELTY:
            probs.append(f"{where}: unknown novelty {c.get('novelty')!r}")
        if not c.get("history"):
            probs.append(f"{where}: no history")
        for h in c.get("history", []):
            if not DATE_RE.match(str(h.get("date", ""))):
                probs.append(f"{where}: history entry without an ISO date")
            if not (h.get("reason") or "").strip():
                probs.append(f"{where}: history entry {h.get('date')} has no reason")
        if c.get("history") and c["history"][-1].get("to") != c.get("status"):
            probs.append(f"{where}: status {c.get('status')!r} does not match the last history entry")
        for e in c.get("evidence", []):
            if e.get("kind") not in EVIDENCE_KINDS:
                probs.append(f"{where}: unknown evidence kind {e.get('kind')!r}")
            if not (e.get("locator") or "").strip():
                probs.append(f"{where}: evidence without a locator")
            if not DATE_RE.match(str(e.get("date", ""))):
                probs.append(f"{where}: evidence {e.get('locator')} without an ISO date")
            if e.get("kind") == "audit" and e.get("verdict") not in VERDICTS:
                probs.append(f"{where}: audit entry needs a verdict in {VERDICTS}")
    for k in ledger.get("corrections", []):
        if not DATE_RE.match(str(k.get("date", ""))):
            probs.append("a correction has no ISO date")
    return probs


def report_problems(root: Path, ledger: dict) -> list[str]:
    """Report files must not call a non-proved, non-cited claim a theorem/lemma or 'proved'."""
    rdir = root / "report"
    if not rdir.is_dir():
        return []
    claims = {c["id"]: c for c in ledger.get("claims", []) if c.get("id")}
    pats = {cid: re.compile(r"(?<![A-Za-z0-9_.\-])" + re.escape(cid) + r"(?![A-Za-z0-9_])") for cid in claims}
    probs = []
    for f in sorted(rdir.glob("*.md")):
        if f.name in GENERATED_REPORT_FILES:
            continue
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if IGNORE_MARK in line or not THEOREM_WORDS_RE.search(line) or NEGATION_RE.search(line):
                continue
            for cid, pat in pats.items():
                st = claims[cid].get("status")
                if st not in ("proved", "cited") and pat.search(line):
                    word = THEOREM_WORDS_RE.search(line).group(0)
                    probs.append(f"report/{f.name}:{n}: {cid} is {st!r} but the line calls it "
                                 f"'{word}' (add '{IGNORE_MARK}' to the line if this is intended)")
    return probs


def run_check(root: Path, enforce_audit: bool | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, warnings). Audit errors apply from the report stage on (or when forced)."""
    ledger = load_ledger(root)
    stage = load_stage(root).get("stage")
    errors = schema_problems(ledger)
    warnings: list[str] = []
    after_audit = stage == "done" or (stage in STAGES and STAGES.index(stage) > STAGES.index("audit"))
    if enforce_audit is None:
        enforce_audit = after_audit
    for c in ledger.get("claims", []):
        cid = c.get("id")
        errors += [f"{cid} [{c.get('status')}]: {p}" for p in status_problems(root, c)]
        aps = audit_problems(root, c)
        if enforce_audit:
            errors += [f"{cid} [{c.get('status')}]: {p}" for p in aps]
        elif stage == "audit":
            warnings += [f"{cid} [{c.get('status')}]: audit pending: {p}" for p in aps]
        if c.get("novelty", "unchecked") == "unchecked" and stage in STAGES and \
                STAGES.index(stage) > STAGES.index("literature"):
            warnings.append(f"{cid}: novelty still 'unchecked'")
    errors += report_problems(root, ledger)
    return errors, warnings


# ---------------------------------------------------------------- stage gates

def _ready(root: Path, rel: str) -> list[str]:
    p = root / rel
    if not p.is_file():
        return [f"{rel} does not exist"]
    text = p.read_text(encoding="utf-8")
    if TODO_MARK in text:
        return [f"{rel} still contains {TODO_MARK} markers (fill them in and delete the markers)"]
    if len(text.strip()) < 40:
        return [f"{rel} is (nearly) empty"]
    return []


def gate_problems(root: Path, stage: str) -> list[str]:
    """What blocks leaving `stage`. Empty list = gate passes."""
    ledger = load_ledger(root)
    claims = ledger.get("claims", [])
    probs: list[str] = []
    if stage == "formalize":
        probs += _ready(root, "formalization/definitions.md")
        if not claims:
            probs.append("the ledger has no claims; register each precise claim with `ffi claim add`")
    elif stage == "literature":
        probs += _ready(root, "literature/map.md")
        probs += [f"{c['id']}: novelty is still 'unchecked' (set known / partly-known / not-found / n/a)"
                  for c in claims if c.get("novelty", "unchecked") == "unchecked"]
    elif stage == "falsify":
        probs += _ready(root, "experiments/falsification.md")
        f = root / "experiments/falsification.md"
        if f.is_file():
            text = f.read_text(encoding="utf-8")
            probs += [f"{c['id']}: no falsification attempt recorded in experiments/falsification.md"
                      for c in claims if not re.search(r"(?<![A-Za-z0-9_.\-])" + re.escape(c["id"])
                                                       + r"(?![A-Za-z0-9_])", text)]
    elif stage == "audit":
        if not (root / "audit/BRIEF.md").is_file():
            probs.append("audit/BRIEF.md missing; run `ffi brief`")
    elif stage == "report":
        probs += _ready(root, "report/REPORT.md")
        rp = root / "report/REPORT.md"
        if rp.is_file() and not re.search(r"^#+.*(could not|cannot|not)\s+(be\s+)?verif", rp.read_text(encoding="utf-8"),
                                          re.IGNORECASE | re.MULTILINE):
            probs.append("report/REPORT.md needs a section headed 'What we could not verify'")
        if not (root / "report/claims_table.md").is_file():
            probs.append("report/claims_table.md missing; run `ffi report`")
    elif stage == "publish":
        probs += _ready(root, "report/PUBLICATION.md")
    if stage in STAGES and STAGES.index(stage) >= STAGES.index("falsify"):
        errs, _ = run_check(root, enforce_audit=STAGES.index(stage) >= STAGES.index("audit"))
        probs += [f"ffi check: {e}" for e in errs]
    return probs
