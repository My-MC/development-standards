import tempfile
import unittest
from pathlib import Path

from scripts import devstd as d


class SyncTests(unittest.TestCase):
    def test_preserve(self):
        block = d.outputs()["templates/AGENTS.md"]
        old = "local\n" + block + "footer"
        self.assertEqual(d.merge(old, block), old)

    def test_legacy_edit(self):
        with self.assertRaises(ValueError):
            d.merge("## 開発標準 v1.0.0 — Team\ncustom", "new")

    def test_broken(self):
        for s in [d.START, d.END, d.END + d.START, d.START * 2 + d.END]:
            with self.assertRaises(ValueError):
                d.merge(s, "new")

    def test_dry_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve()
            files = {"a": "x"}
            self.assertTrue(d.apply(path, files, False))
            self.assertFalse((path / "a").exists())
            d.apply(path, files, True)
            self.assertFalse(d.apply(path, files, True))

    def test_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp).resolve()
            (path / "bad").symlink_to(path / "other")
            with self.assertRaises(ValueError):
                d.apply(path, {"a": "x", "bad": "y"}, True)
            self.assertFalse((path / "a").exists())

    def test_sources(self):
        self.assertEqual(
            set(d.ORDER), {p.stem for p in (d.ROOT / "standards").glob("*.md")}
        )
        self.assertEqual(len(d.ORDER), len(set(d.ORDER)))
