#!/usr/bin/env python3
"""Regression tests for issue #26: scripts must print non-ASCII wiki text
without UnicodeEncodeError on a legacy code page (Windows cp1252) console."""

import importlib.util
import io
import sys
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
SCRIPTS = REPO / "skills" / "llm-wiki" / "scripts"

SCRIPT_NAMES = ("wiki_search.py", "wiki_lint.py", "wiki_stats.py")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LegacyConsoleOutputTests(unittest.TestCase):
    def test_stream_reconfigure_guard_present(self):
        """Each printing script must force UTF-8 on its output streams."""
        for name in SCRIPT_NAMES:
            source = (SCRIPTS / name).read_text(encoding="utf-8")
            self.assertIn('reconfigure(encoding="utf-8", errors="replace")',
                          source, msg=f"{name} lacks the UTF-8 output guard")

    def test_print_survives_cp1252_console(self):
        """Importing under a cp1252 stdout must reconfigure it, so printing
        a non-ASCII title (issue page title: 'Kuźnia (Vega III)') succeeds."""
        for name in SCRIPT_NAMES:
            with self.subTest(script=name):
                real_stdout, real_stderr = sys.stdout, sys.stderr
                buffer = io.BytesIO()
                # A cp1252 TextIOWrapper, like the one Python installs on a
                # Windows console (PYTHONIOENCODING=cp1252) — reconfigurable.
                fake = io.TextIOWrapper(buffer, encoding="cp1252")
                try:
                    sys.stdout = sys.stderr = fake
                    load_module(f"enc_{name[:-3]}", SCRIPTS / name)
                    # After import, the streams must have been reconfigured
                    # to UTF-8 by the module-level guard.
                    self.assertEqual(sys.stdout.encoding.lower(), "utf-8",
                                     msg=f"{name} did not reconfigure stdout")
                    print("Kuźnia plan 中文")
                    sys.stdout.flush()
                finally:
                    sys.stdout, sys.stderr = real_stdout, real_stderr
                self.assertIn("Kuźnia plan", fake.detach().getvalue().decode("utf-8"))


if __name__ == "__main__":
    unittest.main()
