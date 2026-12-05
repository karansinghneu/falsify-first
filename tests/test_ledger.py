import json
import unittest

from .helpers import InvestigationCase, run


class TestInit(InvestigationCase):
    def test_creates_layout(self):
        for rel in ["idea.md", "claims.json", "stage.json", "formalization/definitions.md",
                    "literature/map.md", "experiments/falsification.md", "report/REPORT.md",
                    "report/PUBLICATION.md"]:
            self.assertTrue((self.root / rel).is_file(), rel)
        for d in ["formalization", "literature", "experiments", "proofs", "audit", "report"]:
            self.assertTrue((self.root / d).is_dir(), d)
        led = self.ledger()
        self.assertEqual(led["author"], "author-model")
        self.assertEqual(led["claims"], [])
        self.assertEqual(json.loads((self.root / "stage.json").read_text())["stage"], "formalize")
        self.assertIn("sum of two primes", (self.root / "idea.md").read_text())

    def test_refuses_nonempty_dir(self):
        code, out = run("init", "another idea", "--path", str(self.root))
        self.assertEqual(code, 2)
        self.assertIn("not empty", out)

    def test_no_investigation_found(self):
        code, out = run("-C", str(self.tmp), "claim", "list")
        self.assertEqual(code, 2)
        self.assertIn("no investigation found", out)


class TestClaimLifecycle(InvestigationCase):
    def test_add_autoid_and_list(self):
        self.ok("claim", "add", "first claim")
        self.ok("claim", "add", "second claim")
        ids = [c["id"] for c in self.ledger()["claims"]]
        self.assertEqual(ids, ["C1", "C2"])
        c = self.claim("C1")
        self.assertEqual(c["status"], "conjecture")
        self.assertEqual(c["author"], "author-model")
        self.assertEqual(c["history"][0]["date"], "2026-12-01")
        out = self.ok("claim", "list")
        self.assertIn("C2", out)

    def test_duplicate_and_bad_ids(self):
        self.ok("claim", "add", "x", "--id", "T1")
        self.assertEqual(self.ffi("claim", "add", "y", "--id", "T1")[0], 2)
        self.assertEqual(self.ffi("claim", "add", "y", "--id", "1bad")[0], 2)

    def test_status_change_requires_reason(self):
        self.ok("claim", "add", "x", "--id", "A")
        code, out = self.ffi("claim", "update", "A", "--status", "incomplete")
        self.assertEqual(code, 2)
        self.assertIn("--reason", out)

    def test_proved_refused_without_proof_then_accepted(self):
        self.ok("claim", "add", "x", "--id", "A")
        code, out = self.ffi("claim", "update", "A", "--status", "proved", "--reason", "done")
        self.assertEqual(code, 1)
        self.assertIn("Refused", out)
        self.ok("claim", "evidence", "A", "--kind", "proof", "--locator", "proofs/A.md")
        code, out = self.ffi("claim", "update", "A", "--status", "proved", "--reason", "done")
        self.assertEqual(code, 1, "proof file does not exist yet")
        self.write("proofs/A.md", "Proof. ...\n")
        self.ok("claim", "update", "A", "--status", "proved", "--reason", "proof written")
        c = self.claim("A")
        self.assertEqual(c["status"], "proved")
        self.assertEqual([h["to"] for h in c["history"]], ["conjecture", "proved"])
        self.assertEqual(c["history"][-1]["reason"], "proof written")

    def test_computation_alone_never_proves(self):
        self.ok("claim", "add", "x", "--id", "A")
        self.write("experiments/run.py", "print(1)\n")
        self.ok("claim", "evidence", "A", "--kind", "computation", "--locator", "experiments/run.py",
                "--command", "python experiments/run.py")
        code, out = self.ffi("claim", "update", "A", "--status", "proved", "--reason", "all cases pass")
        self.assertEqual(code, 1)
        self.assertIn("never a proof", out)
        self.ok("claim", "update", "A", "--status", "empirical", "--reason", "exhaustive to n=10")

    def test_downgrade_records_dated_correction(self):
        self.ok("claim", "add", "x", "--id", "A")
        self.write("proofs/A.md", "Proof.\n")
        self.write("experiments/cx.md", "Counterexample: n = 7.\n")
        self.ok("claim", "evidence", "A", "--kind", "proof", "--locator", "proofs/A.md")
        self.ok("claim", "update", "A", "--status", "proved", "--reason", "proof")
        self.ok("claim", "evidence", "A", "--kind", "counterexample", "--locator", "experiments/cx.md")
        self.ok("claim", "update", "A", "--status", "refuted", "--reason", "reviewer found n = 7")
        corr = self.ledger()["corrections"]
        self.assertEqual(len(corr), 1)
        self.assertEqual(corr[0]["date"], "2026-12-01")
        self.assertIn("proved → refuted", corr[0]["text"])

    def test_statement_change_and_novelty(self):
        self.ok("claim", "add", "old wording", "--id", "A")
        self.ok("claim", "update", "A", "--statement", "new wording", "--reason", "made precise")
        self.ok("claim", "update", "A", "--novelty", "known")
        c = self.claim("A")
        self.assertEqual(c["statement"], "new wording")
        self.assertEqual(c["novelty"], "known")
        self.assertEqual(c["history"][-1]["previous_statement"], "old wording")

    def test_audit_evidence_needs_verdict_and_by(self):
        self.ok("claim", "add", "x", "--id", "A")
        self.assertEqual(self.ffi("claim", "evidence", "A", "--kind", "audit", "--locator", "audit/r.md",
                                  "--by", "other")[0], 2)
        self.assertEqual(self.ffi("claim", "evidence", "A", "--kind", "audit", "--locator", "audit/r.md",
                                  "--verdict", "empirical")[0], 2)

    def test_show_and_correct(self):
        self.ok("claim", "add", "x", "--id", "A")
        self.ok("correct", "fixed a typo in the definition of A", "--claim", "A")
        self.assertEqual(self.ffi("correct", "x", "--claim", "NOPE")[0], 2)
        out = self.ok("claim", "show", "A")
        self.assertIn("conjecture", out)
        out = self.ok("claim", "show", "A", "--json")
        self.assertEqual(json.loads(out)["id"], "A")


if __name__ == "__main__":
    unittest.main()
