import json
import os
import unittest

from .helpers import REPO, InvestigationCase, run

FILLED = "Filled in by the investigator. Nothing left to do in this file.\n"


class TestAdvanceGating(InvestigationCase):
    def stage(self):
        return json.loads((self.root / "stage.json").read_text())["stage"]

    def refused(self, *needles):
        code, out = self.ffi("advance")
        self.assertEqual(code, 1, out)
        self.assertIn("Refusing", out)
        for n in needles:
            self.assertIn(n, out)
        return out

    def advanced(self, to):
        self.ok("advance")
        self.assertEqual(self.stage(), to)

    def test_formalize_gate(self):
        self.refused("TODO(ffi)", "no claims")
        self.assertEqual(self.stage(), "formalize")
        self.write("formalization/definitions.md", FILLED)
        self.refused("no claims")
        self.ok("claim", "add", "x", "--id", "A")
        self.advanced("literature")

    def test_literature_gate_needs_novelty(self):
        self.set_stage("literature")
        self.ok("claim", "add", "x", "--id", "A")
        self.write("literature/map.md", FILLED)
        self.refused("novelty is still 'unchecked'")
        self.ok("claim", "update", "A", "--novelty", "known")
        self.advanced("falsify")

    def test_falsify_gate_needs_every_claim_attacked(self):
        self.set_stage("falsify")
        self.ok("claim", "add", "x", "--id", "A", "--novelty", "known")
        self.ok("claim", "add", "y", "--id", "B", "--novelty", "known")
        self.write("experiments/falsification.md", "## A\nTried n <= 100, no counterexample.\n" + FILLED)
        self.refused("B: no falsification attempt")
        self.write("experiments/falsification.md", "## A\nTried.\n## B\nTried.\n" + FILLED)
        self.advanced("prove")

    def test_prove_gate_runs_check(self):
        self.set_stage("prove")
        self.ok("claim", "add", "x", "--id", "A", "--novelty", "known")
        led = self.ledger()
        led["claims"][0]["status"] = "proved"
        led["claims"][0]["history"].append({"date": "2026-12-01", "from": "conjecture", "to": "proved",
                                            "reason": "hand-edited"})
        (self.root / "claims.json").write_text(json.dumps(led))
        self.refused("ffi check")
        self.write("proofs/A.md", "Proof.\n")
        self.ok("claim", "evidence", "A", "--kind", "proof", "--locator", "proofs/A.md")
        self.advanced("audit")

    def test_audit_gate(self):
        self.set_stage("audit")
        self.ok("claim", "add", "x", "--id", "A", "--novelty", "not-found")
        self.write("proofs/A.md", "Proof.\n")
        self.ok("claim", "evidence", "A", "--kind", "proof", "--locator", "proofs/A.md")
        self.ok("claim", "update", "A", "--status", "proved", "--reason", "proof")
        self.refused("audit/BRIEF.md missing", "independent audit")
        self.ok("brief")
        self.refused("independent audit")
        self.write("audit/codex/REPORT.md", "Audit report.\n")
        self.ok("claim", "evidence", "A", "--kind", "audit", "--by", "codex-gpt", "--independent",
                "--verdict", "proved", "--locator", "audit/codex/REPORT.md")
        self.advanced("report")

    def test_report_and_publish_gates_then_done(self):
        self.set_stage("report")
        self.ok("claim", "add", "x", "--id", "A", "--novelty", "n/a")
        self.refused("TODO(ffi)", "claims_table.md missing")
        self.write("report/REPORT.md", "# R\n\nC1 summary.\n" + FILLED)
        self.ok("report")
        self.refused("What we could not verify")
        self.write("report/REPORT.md", "# R\n\n## What we could not verify\n\nNothing was skipped.\n" + FILLED)
        self.advanced("publish")
        self.refused("PUBLICATION.md")
        self.write("report/PUBLICATION.md", FILLED)
        self.advanced("done")
        out = self.ok("advance")
        self.assertIn("Already done", out)

    def test_stage_command_shows_gate(self):
        out = self.ok("stage")
        self.assertIn("Stage 1/7: formalize", out)
        self.assertIn("01-formalize.md", out)
        self.assertIn("NOT passed", out)


class TestPromptBriefReport(InvestigationCase):
    def test_prompt_is_self_contained(self):
        self.ok("claim", "add", "Every even n in (2, 10^4] is a sum of two primes", "--id", "G1")
        out = self.ok("prompt", "falsify")
        self.assertIn("stage 3 of 7: falsify", out)
        self.assertIn("Computational evidence is never a proof", out)  # rules.md
        self.assertIn("| `refuted` |", out)                            # claim-status.md
        self.assertIn("# Stage 3: Falsify", out)                       # stage protocol
        self.assertIn("G1 [conjecture", out)                            # ledger
        self.assertIn("sum of two primes", out)                         # idea
        self.assertIn("ffi claim", out)                                 # return format

    def test_prompt_defaults_to_current_stage(self):
        self.assertIn("stage 1 of 7: formalize", self.ok("prompt"))

    def test_prompt_outside_investigation(self):
        code, out = run("-C", str(self.tmp), "prompt", "literature")
        self.assertEqual(code, 0, out)
        self.assertIn("# Stage 2: Literature", out)
        self.assertNotIn("Current claim ledger", out)

    def test_prompt_rejects_unknown_stage(self):
        self.assertEqual(self.ffi("prompt", "vibes")[0], 2)

    def test_every_stage_prompt_renders(self):
        for st in ["formalize", "literature", "falsify", "prove", "audit", "report", "publish"]:
            out = self.ok("prompt", st)
            self.assertIn("## Goal", out)
            self.assertIn("## Exit gate", out)

    def test_brief(self):
        self.ok("claim", "add", "x", "--id", "A")
        self.ok("claim", "evidence", "A", "--kind", "proof", "--locator", "https://example.org/a")
        self.ok("claim", "update", "A", "--status", "proved", "--reason", "proof")
        self.ok("brief")
        text = (self.root / "audit/BRIEF.md").read_text()
        self.assertIn("### A (ledger status: proved)", text)
        self.assertIn("different model", text)
        self.assertIn("Never use the author's implementation", text)

    def test_report_table(self):
        self.ok("claim", "add", "x", "--id", "A")
        self.ok("report")
        text = (self.root / "report/claims_table.md").read_text()
        self.assertIn("`CONJECTURE`", text)
        self.assertIn("| A |", text)

    def test_protocol_command(self):
        self.assertIn("# Global rules", self.ok("protocol", "rules"))
        self.assertIn("# Stage 5: Audit", self.ok("protocol", "audit"))
        self.assertEqual(self.ffi("protocol", "nope")[0], 2)


class TestWorkedExample(unittest.TestCase):
    def test_decisive_sat_example_passes_check(self):
        old = os.environ.pop("FFI_TODAY", None)
        try:
            code, out = run("-C", str(REPO / "examples" / "decisive-sat"), "check")
        finally:
            if old is not None:
                os.environ["FFI_TODAY"] = old
        self.assertEqual(code, 0, out)


if __name__ == "__main__":
    unittest.main()
