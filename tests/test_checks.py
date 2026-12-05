import json
import unittest

from .helpers import InvestigationCase


def add_ev(case, cid, kind, locator, *extra):
    case.ok("claim", "evidence", cid, "--kind", kind, "--locator", locator, *extra)


def force_status(case, cid, status):
    """Write a status straight into claims.json, bypassing `claim update`, to test the linter."""
    led = case.ledger()
    for c in led["claims"]:
        if c["id"] == cid:
            c["history"].append({"date": "2026-12-01", "from": c["status"], "to": status, "reason": "test"})
            c["status"] = status
    (case.root / "claims.json").write_text(json.dumps(led))


class TestStatusRules(InvestigationCase):
    def check(self, *flags):
        return self.ffi("check", *flags)

    def setUp(self):
        super().setUp()
        self.ok("claim", "add", "claim A", "--id", "A")

    def test_conjecture_needs_no_evidence(self):
        self.assertEqual(self.check()[0], 0)

    def test_proved_pass_and_fail(self):
        self.write("proofs/A.md", "Proof.\n")
        add_ev(self, "A", "proof", "proofs/A.md")
        self.ok("claim", "update", "A", "--status", "proved", "--reason", "proof")
        self.assertEqual(self.check()[0], 0)
        (self.root / "proofs/A.md").unlink()
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("proof file not found", out)

    def test_proved_without_proof_entry_fails(self):
        force_status(self, "A", "proved")
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("proved needs a proof", out)

    def test_url_locators_are_accepted(self):
        add_ev(self, "A", "proof", "https://example.org/report.md#sec-4")
        self.ok("claim", "update", "A", "--status", "proved", "--reason", "published proof")
        self.assertEqual(self.check()[0], 0)

    def test_locator_anchor_and_line_suffix(self):
        self.write("proofs/A.md", "Proof.\n")
        add_ev(self, "A", "proof", "proofs/A.md#lemma-2")
        add_ev(self, "A", "proof", "proofs/A.md:10-20")
        self.ok("claim", "update", "A", "--status", "proved", "--reason", "proof")
        self.assertEqual(self.check()[0], 0)

    def test_cited_pass_and_fail(self):
        add_ev(self, "A", "citation", "Smith 2001")
        code, out = self.ffi("claim", "update", "A", "--status", "cited", "--reason", "known")
        self.assertEqual(code, 1)
        self.assertIn("theorem", out)
        add_ev(self, "A", "citation", "Smith 2001, Thm 3.2")
        self.ok("claim", "update", "A", "--status", "cited", "--reason", "known")
        self.assertEqual(self.check()[0], 0)
        for loc in ["Smith 2001, Lemma 4", "Smith 2001, §5", "Smith 2001, p. 17", "Smith 2001, Def. 2.4",
                    "Smith 2001, Appendix"]:
            from ffi.checks import CITATION_RE
            self.assertTrue(CITATION_RE.search(loc), loc)

    def test_empirical_pass_and_fail(self):
        self.write("experiments/run.py", "print(1)\n")
        add_ev(self, "A", "computation", "experiments/run.py")
        code, out = self.ffi("claim", "update", "A", "--status", "empirical", "--reason", "data")
        self.assertEqual(code, 1)
        self.assertIn("no command", out)
        add_ev(self, "A", "computation", "experiments/missing.py", "--command", "python experiments/missing.py")
        self.assertEqual(self.ffi("claim", "update", "A", "--status", "empirical", "--reason", "data")[0], 1)
        add_ev(self, "A", "computation", "experiments/run.py", "--command", "python experiments/run.py")
        self.ok("claim", "update", "A", "--status", "empirical", "--reason", "data")
        self.assertEqual(self.check()[0], 0)

    def test_refuted_pass_and_fail(self):
        force_status(self, "A", "refuted")
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("counterexample", out)
        self.write("experiments/cx.md", "n = 7\n")
        add_ev(self, "A", "counterexample", "experiments/cx.md")
        self.assertEqual(self.check()[0], 0)

    def test_schema_errors(self):
        led = self.ledger()
        led["claims"][0]["status"] = "probably-true"
        (self.root / "claims.json").write_text(json.dumps(led))
        code, out = self.check()
        self.assertEqual(code, 1)
        self.assertIn("unknown status", out)


class TestAuditRule(InvestigationCase):
    def setUp(self):
        super().setUp()
        self.ok("claim", "add", "claim A", "--id", "A", "--novelty", "not-found")
        self.write("proofs/A.md", "Proof.\n")
        add_ev(self, "A", "proof", "proofs/A.md")
        self.ok("claim", "update", "A", "--status", "proved", "--reason", "proof")

    def audit(self, by, verdict="proved", independent=True):
        extra = ["--independent"] if independent else []
        self.write("audit/r.md", "Audit report.\n")
        add_ev(self, "A", "audit", "audit/r.md", "--by", by, "--verdict", verdict, *extra)

    def test_not_enforced_before_audit_stage(self):
        self.set_stage("prove")
        self.assertEqual(self.ffi("check")[0], 0)

    def test_warning_during_audit_stage(self):
        self.set_stage("audit")
        code, out = self.ffi("check")
        self.assertEqual(code, 0)
        self.assertIn("audit pending", out)
        self.assertEqual(self.ffi("check", "--audit")[0], 1)

    def test_enforced_from_report_stage(self):
        self.set_stage("report")
        code, out = self.ffi("check")
        self.assertEqual(code, 1)
        self.assertIn("no audit entry", out)

    def test_author_cannot_audit_own_claim(self):
        self.set_stage("report")
        self.audit("author-model")
        code, out = self.ffi("check")
        self.assertEqual(code, 1)
        self.assertIn("other than the author", out)

    def test_non_independent_audit_does_not_count(self):
        self.set_stage("report")
        self.audit("repro-bot", independent=False)
        self.assertEqual(self.ffi("check")[0], 1)

    def test_independent_audit_passes(self):
        self.set_stage("report")
        self.audit("gemini-auditor")
        self.assertEqual(self.ffi("check")[0], 0)

    def test_audit_report_must_exist(self):
        self.set_stage("report")
        add_ev(self, "A", "audit", "audit/missing.md", "--by", "gemini-auditor", "--verdict", "proved",
               "--independent")
        code, out = self.ffi("check")
        self.assertEqual(code, 1)
        self.assertIn("audit report not found", out)

    def test_verdict_mismatch_fails(self):
        self.set_stage("report")
        self.audit("gemini-auditor", verdict="incomplete")
        code, out = self.ffi("check")
        self.assertEqual(code, 1)
        self.assertIn("latest independent audit says 'incomplete'", out)

    def test_conjecture_needs_no_audit(self):
        self.ok("claim", "add", "open problem", "--id", "B", "--novelty", "n/a")
        self.set_stage("report")
        self.audit("gemini-auditor")
        self.assertEqual(self.ffi("check")[0], 0)


class TestReportScan(InvestigationCase):
    def setUp(self):
        super().setUp()
        for cid in ["C1", "C10", "P"]:
            self.ok("claim", "add", f"claim {cid}", "--id", cid)
        add_ev(self, "P", "proof", "https://example.org/p")
        self.ok("claim", "update", "P", "--status", "proved", "--reason", "proof")

    def report(self, text):
        self.write("report/REPORT.md", text)
        return self.ffi("check")

    def test_conjecture_called_theorem_fails(self):
        code, out = self.report("# R\n\nBy Theorem C1, everything follows.\n")
        self.assertEqual(code, 1)
        self.assertIn("report/REPORT.md:3: C1 is 'conjecture'", out)

    def test_conjecture_called_proved_fails(self):
        self.assertEqual(self.report("We have proved C10 in full.\n")[0], 1)

    def test_proved_claim_may_be_called_theorem(self):
        self.assertEqual(self.report("Theorem P holds for all n.\n")[0], 0)

    def test_negation_and_ignore(self):
        self.assertEqual(self.report("C1 is not yet proved.\nConjecture C10 (ffi: ignore) Theorem.\n")[0], 0)

    def test_id_boundaries(self):
        # C1 must not match inside C10 or C1x; only C10's own status matters here.
        self.ok("claim", "evidence", "C10", "--kind", "proof", "--locator", "https://example.org/c10")
        self.ok("claim", "update", "C10", "--status", "proved", "--reason", "proof")
        self.assertEqual(self.report("Theorem C10 holds.\n")[0], 0)

    def test_generated_table_is_not_scanned(self):
        self.write("report/claims_table.md", "| C1 | Theorem |\n")
        self.assertEqual(self.ffi("check")[0], 0)


if __name__ == "__main__":
    unittest.main()
