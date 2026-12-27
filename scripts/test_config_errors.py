"""Regression tests for selected TOML configuration errors.

Run with: python -m unittest discover -s scripts -p test_config_errors.py
These tests exercise the CLI dispatcher without building or modifying fixtures.
"""
import contextlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import run


VALID_CASE = '[[case]]\nname="fibonacci"\nfile="fibonacci.asm"\n[case.expect]\n'


class PassingRunner:
    def __init__(self, case):
        self.case = case

    def run(self):
        return True


class ConfigErrorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for filename in ("test_asm.toml", "test_sim.toml", "test_integ.toml"):
            (self.root / filename).write_text(VALID_CASE, encoding="utf-8")
        for name in ("asm", "sim"):
            (self.root / name).touch()
        for name, value in (
            ("CONFIG_DIR", str(self.root)),
            ("ASM_EXE", str(self.root / "asm")),
            ("SIM_EXE", str(self.root / "sim")),
        ):
            p = patch.object(run.env, name, value)
            p.start()
            self.addCleanup(p.stop)
        for cls in ("AssemblerRunner", "SimulatorRunner", "IntegrationRunner"):
            p = patch.object(run.core, cls, PassingRunner)
            p.start()
            self.addCleanup(p.stop)

    def invoke(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with patch("sys.argv", ["run.py", *args]), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = run.main()
        return code, out.getvalue(), err.getvalue()

    def test_good_config(self):
        code, out, err = self.invoke("--all")
        self.assertEqual(code, 0)
        self.assertIn("3/3 Passed", out)
        self.assertEqual(err, "")

    def test_invalid_toml_does_not_hide_a_selected_suite(self):
        (self.root / "test_asm.toml").write_text("[invalid\n", encoding="utf-8")
        code, out, err = self.invoke("--all")
        self.assertNotEqual(code, 0)
        self.assertIn("2/2 Passed (incomplete)", out)
        self.assertNotIn("Total Summary", out)
        self.assertIn("test_asm.toml", err)
        self.assertIn("Test run incomplete", err)

    def test_missing_selected_config(self):
        (self.root / "test_asm.toml").unlink()
        code, out, err = self.invoke("--asm")
        self.assertNotEqual(code, 0)
        self.assertIn("test_asm.toml", err)
        self.assertNotIn("No tests found", out)

    def test_invalid_structure_or_encoding(self):
        path = self.root / "test_asm.toml"
        for content in (b"", b"case=123\n", b"case=[1]\n", b"\xff"):
            with self.subTest(content=content):
                path.write_bytes(content)
                code, out, err = self.invoke("--asm")
                self.assertNotEqual(code, 0)
                self.assertIn("test_asm.toml", err)
                self.assertNotIn("No tests found", out)

    def test_bad_unselected_config_does_not_block_other_suite(self):
        (self.root / "test_asm.toml").write_text("[invalid\n", encoding="utf-8")
        code, out, err = self.invoke("--sim")
        self.assertEqual(code, 0)
        self.assertIn("1/1 Passed", out)
        self.assertEqual(err, "")

    def test_valid_filter_no_match_is_not_configuration_error(self):
        code, out, err = self.invoke("--asm", "does-not-exist")
        self.assertEqual(code, 0)
        self.assertIn("No tests found", out)
        self.assertEqual(err, "")

    def test_explicit_empty_array_is_valid(self):
        (self.root / "test_asm.toml").write_text("case=[]\n", encoding="utf-8")
        code, out, err = self.invoke("--asm")
        self.assertEqual(code, 0)
        self.assertIn("No tests found", out)
        self.assertEqual(err, "")


if __name__ == "__main__":
    unittest.main()
