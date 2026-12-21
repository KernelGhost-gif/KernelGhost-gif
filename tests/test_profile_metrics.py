#!/usr/bin/env python3
"""Tests for the locally generated profile project metrics SVGs."""

from __future__ import annotations

import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from scripts.render_profile_metrics import read_snapshot, render, render_svg, summarize

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "tests" / "fixtures" / "pulse.json"


class ProfileMetricsTests(unittest.TestCase):
    def test_summarizes_project_states_without_inventing_commit_totals(self) -> None:
        snapshot = {
            "schema_version": 1,
            "projects": [
                {"ci": {"state": "success"}},
                {"ci": {"state": "success"}},
                {"ci": {"state": "running"}},
                {"ci": {"state": "failure"}},
                {"ci": {"state": "no_signal"}},
            ],
        }
        self.assertEqual(
            summarize(snapshot),
            {"monitored": 5, "passing": 2, "running": 1, "other": 2},
        )

    def test_unknown_states_are_kept_in_other_count(self) -> None:
        snapshot = {"projects": [{"ci": {"state": "something-new"}}]}
        self.assertEqual(summarize(snapshot)["other"], 1)

    def test_rejects_more_than_twelve_projects(self) -> None:
        with self.assertRaises(ValueError):
            summarize({"projects": [{}] * 13})

    def test_rendered_svg_is_accessible_and_contains_real_counts(self) -> None:
        snapshot = {
            "schema_version": 1,
            "projects": [
                {"ci": {"state": "success"}},
                {"ci": {"state": "running"}},
                {"ci": {"state": "no_signal"}},
            ],
        }
        svg = render_svg(snapshot, "dark")
        root = ET.fromstring(svg)
        self.assertEqual(root.tag.rsplit("}", 1)[-1], "svg")
        self.assertEqual(root.get("role"), "img")
        self.assertEqual(root.get("aria-labelledby"), "title desc")
        self.assertIn("3", svg)
        self.assertIn(">1<", svg)
        self.assertIn("OTHER STATES", svg)
        self.assertIn("Latest visible default-branch CI state", svg)

    def test_light_and_dark_themes_are_distinct(self) -> None:
        snapshot = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.assertNotEqual(render_svg(snapshot, "dark"), render_svg(snapshot, "light"))

    def test_render_writes_both_theme_variants(self) -> None:
        snapshot = json.loads(FIXTURE.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temporary:
            output_dir = Path(temporary)
            render(snapshot, output_dir)
            for theme in ("dark", "light"):
                path = output_dir / f"project-metrics-{theme}.svg"
                self.assertTrue(path.is_file())
                root = ET.parse(path).getroot()
                self.assertEqual(root.get("role"), "img")

    def test_render_updates_readme_cache_fingerprint(self) -> None:
        snapshot = json.loads(FIXTURE.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            readme = root / "README.md"
            readme.write_text(
                '<img src="profile/project-metrics-dark.svg?v=1" />'
                '<source srcset="profile/project-metrics-light.svg?v=1" />',
                encoding="utf-8",
            )
            digest = render(snapshot, root / "profile", readme)
            updated = readme.read_text(encoding="utf-8")
            self.assertEqual(len(digest), 12)
            self.assertIn(f"project-metrics-dark.svg?v={digest}", updated)
            self.assertIn(f"project-metrics-light.svg?v={digest}", updated)


if __name__ == "__main__":
    unittest.main(verbosity=2)
