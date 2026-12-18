#!/usr/bin/env python3
"""Offline regression tests for the profile evidence compiler."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from collect_pulse import compact_source  # noqa: E402
from render_pulse import render, render_svg, summarize  # noqa: E402


class ProfileEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.fixture = json.loads(
            (ROOT / "tests" / "fixtures" / "pulse.json").read_text(encoding="utf-8")
        )


    def test_cache_compaction_discards_unused_rest_fields(self) -> None:
        raw = {
            "workflow_runs": [{
                "status": "completed",
                "conclusion": "success",
                "name": "Build",
                "updated_at": "2026-12-18T10:00:00Z",
                "html_url": "https://github.com/example/repo/actions/runs/1",
                "head_sha": "unused",
                "repository": {"private": False},
                "large_unused_payload": "x" * 10000,
            }],
            "total_count": 1,
        }
        compact = compact_source("runs", raw)
        self.assertEqual(compact["workflow_runs"][0]["conclusion"], "success")
        self.assertNotIn("large_unused_payload", compact["workflow_runs"][0])
        self.assertNotIn("head_sha", compact["workflow_runs"][0])
        self.assertLess(len(json.dumps(compact)), 1000)

    def test_summary_counts_are_exact(self) -> None:
        self.assertEqual(
            summarize(self.fixture["projects"]),
            {"success": 1, "failure": 1, "running": 1, "no_signal": 1, "unknown": 1},
        )

    def test_dark_and_light_svg_are_well_formed_and_distinct(self) -> None:
        dark = render_svg(self.fixture, "dark")
        light = render_svg(self.fixture, "light")
        ET.fromstring(dark)
        ET.fromstring(light)
        self.assertNotEqual(dark, light)
        self.assertIn("#0b1220", dark)
        self.assertIn("#f7f9fc", light)

    def test_svg_contains_only_static_safe_elements(self) -> None:
        svg = render_svg(self.fixture, "dark")
        root = ET.fromstring(svg)
        forbidden = {"script", "foreignObject", "image", "use", "iframe"}
        for node in root.iter():
            self.assertNotIn(node.tag.rsplit("}", 1)[-1], forbidden)
            for name in node.attrib:
                local = name.rsplit("}", 1)[-1].lower()
                self.assertFalse(local.startswith("on"))
                self.assertNotIn(local, {"href", "style"})

    def test_untrusted_text_is_xml_escaped(self) -> None:
        snapshot = {
            "schema_version": 1,
            "projects": [{
                "name": "Compiler & Runtime <Lab>",
                "repo": "KernelGhost-gif/Compiler",
                "ci": {"state": "success", "workflow": "Build & Test"},
                "last_commit": None,
                "release": None,
                "source_state": "live",
            }],
        }
        svg = render_svg(snapshot, "dark")
        ET.fromstring(svg)
        self.assertIn("Compiler &amp; Runtime &lt;Lab&gt;", svg)
        self.assertNotIn("Compiler & Runtime <Lab>", svg)

    def test_fixture_rendering_is_deterministic(self) -> None:
        first = render_svg(self.fixture, "dark")
        second = render_svg(self.fixture, "dark")
        self.assertEqual(first, second)

    def test_both_outputs_are_written_atomically(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            digest = render(self.fixture, Path(directory))
            dark = Path(directory) / "engineering-pulse-dark.svg"
            light = Path(directory) / "engineering-pulse-light.svg"
            self.assertEqual(len(digest), 12)
            self.assertTrue(dark.is_file())
            self.assertTrue(light.is_file())
            ET.parse(dark)
            ET.parse(light)

    def test_empty_projects_are_supported(self) -> None:
        snapshot = {"schema_version": 1, "projects": []}
        svg = render_svg(snapshot, "dark")
        ET.fromstring(svg)
        self.assertIn("0/0 WITH CI EVIDENCE", svg)


if __name__ == "__main__":
    unittest.main()
