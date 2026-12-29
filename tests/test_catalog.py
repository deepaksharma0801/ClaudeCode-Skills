"""Tests for the scripts that generate the plugin manifests and keep hard-coded counts in sync."""
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import build_marketplace  # noqa: E402
import check_catalog  # noqa: E402


class BuildMarketplace(unittest.TestCase):
    def setUp(self):
        files = {path: json.loads(text) for path, text in build_marketplace.build().items()}
        self.marketplace = files.pop(build_marketplace.OUT)
        self.manifests = files

    def test_one_manifest_per_category(self):
        expected = {ROOT / "skills" / cat / ".claude-plugin" / "plugin.json"
                    for cat in build_marketplace.CATEGORIES}
        self.assertEqual(set(self.manifests), expected)

    def test_every_category_folder_is_published(self):
        folders = {p.name for p in (ROOT / "skills").iterdir() if p.is_dir()}
        self.assertEqual(folders, set(build_marketplace.CATEGORIES))

    def test_entries_point_at_their_manifest(self):
        for entry in self.marketplace["plugins"]:
            manifest = self.manifests[ROOT / entry["source"] / ".claude-plugin" / "plugin.json"]
            for key in ("name", "version", "description"):
                self.assertEqual(entry[key], manifest[key])

    def test_entries_do_not_conflict_with_the_manifest(self):
        # strict: false plus a component list, next to a plugin.json, stops the plugin loading.
        for entry in self.marketplace["plugins"]:
            self.assertNotIn("strict", entry)
            self.assertNotIn("skills", entry)


class CountRules(unittest.TestCase):
    def test_every_hard_coded_count_is_found_and_correct(self):
        for path, pattern, expected in check_catalog.count_rules(check_catalog.skills_by_category()):
            with self.subTest(file=path.name, pattern=pattern):
                match = re.search(pattern, path.read_text(encoding="utf-8"))
                self.assertIsNotNone(match)
                self.assertEqual(int(match.group(1)), expected)


if __name__ == "__main__":
    unittest.main()
