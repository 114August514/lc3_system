"""Regression tests for locating the test runner's build products."""

from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from lc3test.env import find_build_dir


class FindBuildDirTest(unittest.TestCase):
    def test_complete_build_beats_empty_or_partial_debug_dir(self):
        for suffix in ('', '.exe'):
            with self.subTest(suffix=suffix), TemporaryDirectory() as tmp:
                root = Path(tmp)
                debug = root / 'cmake-build-debug'
                build = root / 'build'
                debug.mkdir()
                build.mkdir()
                asm, sim = 'lc3_asm' + suffix, 'lc3_sim' + suffix
                for name in (asm, sim):
                    (build / name).touch()
                self.assertEqual(Path(find_build_dir(tmp, asm, sim)), build)
                (debug / asm).touch()
                self.assertEqual(Path(find_build_dir(tmp, asm, sim)), build)
                (debug / sim).touch()
                self.assertEqual(Path(find_build_dir(tmp, asm, sim)), debug)

    def test_missing_products_fall_back_to_build(self):
        with TemporaryDirectory() as tmp:
            self.assertEqual(Path(find_build_dir(tmp, 'lc3_asm', 'lc3_sim')), Path(tmp) / 'build')


if __name__ == '__main__':
    unittest.main()
