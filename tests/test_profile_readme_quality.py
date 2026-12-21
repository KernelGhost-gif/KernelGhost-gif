#!/usr/bin/env python3
"""Offline quality tests for the profile README, real repositories and fun widgets."""

from __future__ import annotations

import json
import re
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
README_PATH = ROOT / "README.md"
CATALOG_PATH = ROOT / "profile" / "project-catalog.json"
WIDGETS_PATH = ROOT / "profile" / "widget-sources.json"

AREAS = {
    "systems", "testing", "security", "android", "languages", "tooling",
    "distributed", "debugging", "ai", "simulation", "hardware",
}
STATIC_SVGS = (
    "assets/arcade-header.svg",
    "assets/project-constellation.svg",
    "profile/engineering-pulse-dark.svg",
    "profile/engineering-pulse-light.svg",
)
ANIMATED_SVGS = (
    "profile/commit-caterpillar.svg",
    "profile/commit-pet.svg",
)
FORBIDDEN_SVG_ELEMENTS = {"script", "foreignObject", "iframe", "object", "embed", "image", "use", "set"}
VANITY_WIDGETS = (
    "github/stars/",
    "github-readme-stats.vercel.app",
    "streak-stats.demolab.com",
    "github-readme-streak-stats",
    "komarev.com",
    "github-profile-trophy",
    "metrics.lecoq.io",
    "profile-counter.glitch.me",
)


class ProfileReadmeQualityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.readme = README_PATH.read_text(encoding="utf-8")
        cls.catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        cls.widgets = json.loads(WIDGETS_PATH.read_text(encoding="utf-8"))
        cls.workflow = (ROOT / ".github" / "workflows" / "profile-pulse.yml").read_text(encoding="utf-8")

    def test_catalog_header_and_shape(self) -> None:
        self.assertEqual(self.catalog.get("schema_version"), 1)
        self.assertEqual(self.catalog.get("owner"), "KernelGhost-gif")
        self.assertGreaterEqual(len(self.catalog.get("projects", [])), 20)
        self.assertEqual(len({p["repo"].casefold() for p in self.catalog["projects"]}), len(self.catalog["projects"]))

    def test_every_catalogued_repository_is_linked(self) -> None:
        for project in self.catalog["projects"]:
            with self.subTest(repository=project["repo"]):
                repo = project["repo"]
                name = project["name"]
                url = project["url"]
                self.assertRegex(repo, r"^[A-Za-z0-9._-]+$")
                self.assertIn(project["area"], AREAS)
                self.assertTrue(20 <= len(project["summary"]) <= 120)
                self.assertEqual(url, f"https://github.com/KernelGhost-gif/{repo}")
                self.assertIn(url, self.readme)
                self.assertTrue(f"[{name}](" in self.readme or f'<a href="{url}">{name}</a>' in self.readme)

    def test_static_svgs_are_accessible_and_safe(self) -> None:
        for relative in STATIC_SVGS:
            with self.subTest(asset=relative):
                path = ROOT / relative
                root = ET.parse(path).getroot()
                self.assertEqual(root.tag.rsplit("}", 1)[-1], "svg")
                self.assertTrue(root.get("viewBox"))
                self.assertEqual(root.get("role"), "img")
                tags = [node.tag.rsplit("}", 1)[-1] for node in root.iter()]
                self.assertIn("title", tags)
                self.assertIn("desc", tags)
                self.assertFalse(FORBIDDEN_SVG_ELEMENTS.intersection(tags))

    def test_animated_widgets_have_accessible_motion_aware_markup(self) -> None:
        for relative in ANIMATED_SVGS:
            with self.subTest(asset=relative):
                path = ROOT / relative
                content = path.read_text(encoding="utf-8")
                root = ET.fromstring(content)
                self.assertEqual(root.tag.rsplit("}", 1)[-1], "svg")
                self.assertTrue(root.get("viewBox"))
                self.assertEqual(root.get("role"), "img")
                self.assertTrue(root.get("aria-labelledby"))
                self.assertIn("prefers-reduced-motion", content)
                tags = {node.tag.rsplit("}", 1)[-1] for node in root.iter()}
                self.assertFalse(FORBIDDEN_SVG_ELEMENTS.intersection(tags))
                if "caterpillar" in relative:
                    self.assertIn("@keyframes", content)
                    self.assertIn("commits eaten", content)
                else:
                    self.assertIn("animateTransform", tags)

    def test_widget_manifest_has_working_purpose_and_fallback_fields(self) -> None:
        self.assertEqual(self.widgets.get("schema_version"), 1)
        self.assertEqual(len(self.widgets.get("widgets", [])), 5)
        seen = set()
        for widget in self.widgets["widgets"]:
            with self.subTest(widget=widget["id"]):
                self.assertNotIn(widget["id"], seen)
                seen.add(widget["id"])
                self.assertTrue(widget["provider"])
                self.assertTrue(widget["purpose"])
                self.assertTrue(widget["fallback"])
                self.assertEqual(urlparse(widget["url"]).scheme, "https")
                self.assertIn(widget["url"], self.readme)

    def test_readme_images_have_alt_text_and_explicit_widths(self) -> None:
        tags = re.findall(r"<img\b([^>]*)>", self.readme, re.IGNORECASE)
        self.assertGreaterEqual(len(tags), 7)
        for attributes in tags:
            with self.subTest(image=attributes[:70]):
                self.assertRegex(attributes, r'\balt="[^"]*"')
                self.assertRegex(attributes, r'\bwidth="[^"]+"')

    def test_every_local_readme_image_exists(self) -> None:
        values = re.findall(r'\bsrc="([^"]+)"', self.readme, re.IGNORECASE)
        values.extend(
            candidate.strip().split()[0]
            for value in re.findall(r'\bsrcset="([^"]+)"', self.readme, re.IGNORECASE)
            for candidate in value.split(",")
            if candidate.strip()
        )
        local_values = [value for value in values if not value.startswith(("https://", "http://", "data:"))]
        self.assertGreaterEqual(len(local_values), 5)
        for value in local_values:
            relative = value.split("?", 1)[0].split("#", 1)[0]
            with self.subTest(target=relative):
                self.assertNotIn("..", Path(relative).parts)
                self.assertTrue((ROOT / relative).is_file())

    def test_readme_uses_distinct_visual_styles(self) -> None:
        self.assertIn("assets/arcade-header.svg", self.readme)
        self.assertIn("assets/project-constellation.svg", self.readme)
        self.assertIn("commit-caterpillar.svg", self.readme)
        self.assertIn("commit-pet.svg", self.readme)
        self.assertIn("skillicons.dev/icons?i=rust", self.readme)
        self.assertNotIn("assets/workbench.svg", self.readme)
        self.assertNotIn("assets/project-map.svg", self.readme)

    def test_readme_has_project_map_two_column_playground_and_visible_telemetry(self) -> None:
        self.assertIn("## Mission map", self.readme)
        self.assertIn("## Playground", self.readme)
        self.assertIn("The commit-eating caterpillar", self.readme)
        self.assertIn("Local wildlife", self.readme)
        self.assertIn("## Workshop telemetry", self.readme)
        self.assertIn("profile/engineering-pulse-dark.svg", self.readme)
        self.assertIn("## Recent activity", self.readme)

    def test_commit_pet_is_generated_without_diary_or_pr_automation(self) -> None:
        self.assertIn("--species cat", self.workflow)
        self.assertIn("--name Glitch", self.workflow)
        self.assertNotIn("--diary", self.workflow)
        self.assertNotIn("pull-requests: write", self.workflow)
        self.assertNotIn("models: read", self.workflow)

    def test_vanity_statistics_stay_absent(self) -> None:
        for widget in VANITY_WIDGETS:
            with self.subTest(widget=widget):
                self.assertNotIn(widget, self.readme)

    def test_readme_has_concise_sections_and_fun_fallbacks(self) -> None:
        expected = (
            "## Playground",
            "The commit-eating caterpillar",
            "Local wildlife",
            "## What I'm tinkering with",
            "## Other tabs",
            "## Workshop telemetry",
            "## Recent activity",
            "Widget credits, fallback notes and CI details",
            "GitHub activity page",
        )
        for phrase in expected:
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.readme)

    def test_workflow_pins_all_actions_and_only_needs_contents_write(self) -> None:
        pins = re.findall(r"^\s+uses:\s+([^\s]+)", self.workflow, re.MULTILINE)
        self.assertEqual(len(pins), 4)
        self.assertTrue(all(re.search(r"@[0-9a-f]{40}$", item) for item in pins))
        self.assertIn("dahan8473/snake-and-commits@", self.workflow)
        self.assertIn("fa9237298c252caad75b2f1fa9bb194675cc83ab", self.workflow)
        self.assertIn("contents: write", self.workflow)
        self.assertIn('cron: "17 4 * * *"', self.workflow)
        self.assertNotIn("pull_request_target:", self.workflow)
        self.assertNotIn("\npull_request:", self.workflow)
        self.assertIn("python3 scripts/prepare_profile_widgets.py", self.workflow)
        self.assertIn("python3 scripts/validate_pulse.py", self.workflow)
        self.assertIn("python3 -m unittest discover -s tests -v", self.workflow)
        self.assertIn("actions/upload-artifact@", self.workflow)

    def test_no_old_snake_or_capsule_header_remains(self) -> None:
        self.assertNotIn("Platane/snk", self.readme)
        self.assertNotIn("capsule-render.vercel.app", self.readme)
        self.assertNotIn("profile/contribution-snake.svg", self.readme)


if __name__ == "__main__":
    unittest.main(verbosity=2)
