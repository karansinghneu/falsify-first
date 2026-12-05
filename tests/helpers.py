import contextlib
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path

from ffi.cli import main

REPO = Path(__file__).resolve().parent.parent


def run(*argv):
    """Run the CLI in-process; return (exit code, stdout+stderr)."""
    out = io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            code = main(list(argv))
        except SystemExit as e:  # argparse errors
            code = e.code
    return code, out.getvalue()


class InvestigationCase(unittest.TestCase):
    """Each test gets a fresh investigation in a temporary folder."""

    author = "author-model"

    def setUp(self):
        self._old_today = os.environ.get("FFI_TODAY")
        os.environ["FFI_TODAY"] = "2026-12-01"
        self.tmp = Path(tempfile.mkdtemp(prefix="ffi-test-"))
        self.root = self.tmp / "inv"
        code, out = run("init", "Toy idea: every even number above 2 is a sum of two primes",
                        "--path", str(self.root), "--author", self.author)
        self.assertEqual(code, 0, out)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)
        if self._old_today is None:
            os.environ.pop("FFI_TODAY", None)
        else:
            os.environ["FFI_TODAY"] = self._old_today

    # convenience wrappers
    def ffi(self, *argv):
        return run("-C", str(self.root), *argv)

    def ok(self, *argv):
        code, out = self.ffi(*argv)
        self.assertEqual(code, 0, out)
        return out

    def write(self, rel, text="Some content long enough to count as filled in, with no markers.\n"):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
        return p

    def set_stage(self, stage):
        state = json.loads((self.root / "stage.json").read_text())
        state["stage"] = stage
        (self.root / "stage.json").write_text(json.dumps(state))

    def ledger(self):
        return json.loads((self.root / "claims.json").read_text())

    def claim(self, cid):
        return next(c for c in self.ledger()["claims"] if c["id"] == cid)
