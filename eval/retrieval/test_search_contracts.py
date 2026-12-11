#!/usr/bin/env python3
"""Contracts for section splitting and lexical retrieval in the Python retriever."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
SCRIPT = REPO / "skills/llm-wiki/scripts/wiki_search.py"
SPEC = importlib.util.spec_from_file_location("wiki_search", SCRIPT)
WIKI_SEARCH = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(WIKI_SEARCH)


class SplitSectionsContractTest(unittest.TestCase):
    def test_retains_empty_preface_and_empty_heading_section(self):
        sections = WIKI_SEARCH.split_sections("Page", "# Heading\n")
        self.assertEqual(
            sections,
            [
                {"heading_path": [], "level": 0, "text": "", "section_index": 0},
                {"heading_path": ["Heading"], "level": 1, "text": "", "section_index": 1},
            ],
        )

    def test_tracks_nested_paths_and_resets_at_parent_level(self):
        sections = WIKI_SEARCH.split_sections(
            "Page",
            "preface\n# One\nalpha\n## Two\nbeta\n# Reset\ngamma",
        )
        self.assertEqual(
            [section["heading_path"] for section in sections],
            [[], ["One"], ["One", "Two"], ["Reset"]],
        )

    def test_replaces_same_level_siblings_when_levels_are_skipped(self):
        sections = WIKI_SEARCH.split_sections(
            "Page",
            "## Alpha\none\n## Beta\ntwo\n# One\n### X\nx\n### Y\ny",
        )
        self.assertEqual(
            [section["heading_path"] for section in sections],
            [[], ["Alpha"], ["Beta"], ["One"], ["One", "X"], ["One", "Y"]],
        )

    def test_ignores_heading_markers_inside_backtick_and_tilde_fences(self):
        sections = WIKI_SEARCH.split_sections(
            "Page",
            "# Real\n```md\n## Backtick\n```\n~~~md\n### Tilde\n~~~\n## Next\nbody",
        )
        self.assertEqual(
            [section["heading_path"] for section in sections],
            [[], ["Real"], ["Real", "Next"]],
        )
        self.assertIn("## Backtick", sections[1]["text"])
        self.assertIn("### Tilde", sections[1]["text"])


class UnicodeLexicalSearchTest(unittest.TestCase):
    def test_ascii_separators_and_case_are_unchanged(self):
        self.assertEqual(WIKI_SEARCH.tokenize("HTTP_2 + Cache-v3.0!"), ["http", "2", "cache", "v3", "0"])
        self.assertEqual(WIKI_SEARCH.tokenize("_ -- !!!"), [])

    def test_tokens_use_unicode_case_and_canonical_normalization(self):
        self.assertEqual(
            WIKI_SEARCH.tokenize("CAFE\u0301 Straße СОФИЯ Αθήνα 部署指南"),
            ["café", "strasse", "софия", "αθήνα", "部署指南"],
        )

    def test_searches_non_latin_wiki_with_and_without_cached_parses(self):
        with tempfile.TemporaryDirectory() as tmp:
            wiki = Path(tmp)
            (wiki / "sofia.md").write_text(
                "---\\ntitle: Со́фия\\n---\\n## Адрес\\nОфис в Софии.\\n",
                encoding="utf-8",
            )
            (wiki / "deploy.md").write_text(
                "---\\ntitle: 部署指南\\n---\\n## 步驟\\n部署指南。\\n",
                encoding="utf-8",
            )
            for query, expected in [
                ("ОФИС В СОФИИ", "sofia.md"),
                ("部署指南", "deploy.md"),
            ]:
                for granularity in ["page", "section"]:
                    with self.subTest(query=query, granularity=granularity):
                        cmd = [
                            sys.executable, str(SCRIPT), query, "--wiki", str(wiki),
                            "--granularity", granularity, "--json", "--no-embed",
                        ]
                        result = subprocess.run(cmd, capture_output=True, encoding="utf-8", check=True)
                        self.assertTrue(result.stdout, result.stderr)
                        payload = json.loads(result.stdout)
                        self.assertEqual(payload["mode"], "lexical")
                        self.assertEqual(payload["results"][0]["rel_path"], expected)
                        for _ in range(2):
                            cached = subprocess.run(
                                [*cmd, "--cache"], capture_output=True, encoding="utf-8", check=True,
                            )
                            self.assertEqual(json.loads(cached.stdout), payload)


if __name__ == "__main__":
    unittest.main()
