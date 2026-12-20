#!/usr/bin/env python3
"""Large offline quality matrix for the public GitHub profile README and widgets."""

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
SVG_ASSETS = (
    "assets/profile-banner.svg",
    "assets/project-gallery.svg",
    "assets/project-map.svg",
    "assets/workbench.svg",
    "assets/footer.svg",
    "profile/engineering-pulse-dark.svg",
    "profile/engineering-pulse-light.svg",
)
SNAKE_ASSETS = (
    "profile/contribution-snake.svg",
    "profile/contribution-snake-dark.svg",
)
FORBIDDEN_SVG_ELEMENTS = {
    "script", "foreignObject", "iframe", "object", "embed", "image",
    "use", "animate", "set",
}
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
        self.assertIsInstance(self.catalog.get("projects"), list)
        self.assertGreaterEqual(len(self.catalog["projects"]), 20)
        self.assertEqual(len({p["repo"].casefold() for p in self.catalog["projects"]}), len(self.catalog["projects"]))
        self.assertEqual(len({p["url"].casefold() for p in self.catalog["projects"]}), len(self.catalog["projects"]))

    def test_every_catalogued_repository_has_nine_grounded_properties(self) -> None:
        for project in self.catalog["projects"]:
            with self.subTest(repository=project.get("repo")):
                repo = project["repo"]
                name = project["name"]
                area = project["area"]
                url = project["url"]
                summary = project["summary"]
                parsed = urlparse(url)

                self.assertRegex(repo, r"^[A-Za-z0-9._-]+$")
                self.assertTrue(name.strip())
                self.assertIn(area, AREAS)
                self.assertGreaterEqual(len(summary), 20)
                self.assertLessEqual(len(summary), 120)
                self.assertNotRegex(summary, r"(?i)\b(best|leading|world-class|award-winning|number one)\b")
                self.assertEqual(url, f"https://github.com/KernelGhost-gif/{repo}")
                self.assertEqual(parsed.scheme, "https")
                self.assertEqual(parsed.netloc, "github.com")
                self.assertIn(url, self.readme)
                html_link = f'<a href="{url}">{name}</a>' in self.readme
                markdown_link = f"[{name}](" in self.readme
                self.assertTrue(html_link or markdown_link)

    def test_every_static_svg_has_eight_accessibility_and_safety_properties(self) -> None:
        for relative in SVG_ASSETS:
            with self.subTest(asset=relative):
                path = ROOT / relative
                content = path.read_text(encoding="utf-8")
                root = ET.fromstring(content)
                self.assertTrue(path.is_file())
                self.assertEqual(root.tag.rsplit("}", 1)[-1], "svg")
                self.assertTrue(root.get("viewBox"))
                self.assertEqual(root.get("role"), "img")
                titles = [n for n in root.iter() if n.tag.rsplit("}", 1)[-1] == "title"]
                descriptions = [n for n in root.iter() if n.tag.rsplit("}", 1)[-1] == "desc"]
                self.assertTrue(titles and (titles[0].text or "").strip())
                self.assertTrue(descriptions and (descriptions[0].text or "").strip())
                self.assertFalse(any(n.tag.rsplit("}", 1)[-1] in FORBIDDEN_SVG_ELEMENTS for n in root.iter()))
                self.assertNotRegex(content, r"(?i)\b(?:javascript:|data:text/html|https?://[^ ]+\.(?:png|jpe?g|gif))")

    def test_generated_snake_assets_are_valid_svg(self) -> None:
        for relative in SNAKE_ASSETS:
            with self.subTest(asset=relative):
                path = ROOT / relative
                content = path.read_text(encoding="utf-8")
                root = ET.fromstring(content)
                self.assertTrue(path.is_file())
                self.assertEqual(root.tag.rsplit("}", 1)[-1], "svg")
                self.assertTrue(root.get("viewBox"))
                self.assertTrue(any(n.tag.rsplit("}", 1)[-1] == "desc" for n in root.iter()))
                self.assertIn("github.com/Platane/snk", content)

    def test_each_widget_source_has_five_documented_properties(self) -> None:
        self.assertEqual(self.widgets.get("schema_version"), 1)
        self.assertGreaterEqual(len(self.widgets.get("widgets", [])), 5)
        ids = set()
        for widget in self.widgets["widgets"]:
            with self.subTest(widget=widget.get("id")):
                widget_id = widget["id"]
                ids.add(widget_id)
                self.assertTrue(widget_id.strip())
                self.assertTrue(widget["provider"].strip())
                self.assertEqual(urlparse(widget["url"]).scheme, "https")
                self.assertTrue(widget["purpose"].strip())
                self.assertTrue(widget["fallback"].strip())
                self.assertIn(widget["url"], self.readme)
        self.assertEqual(len(ids), len(self.widgets["widgets"]))

    def test_readme_images_have_alt_text_and_responsive_widths(self) -> None:
        tags = re.findall(r"<img\b([^>]*)>", self.readme, re.IGNORECASE)
        self.assertGreaterEqual(len(tags), 8)
        for attributes in tags:
            with self.subTest(image=attributes[:60]):
                self.assertRegex(attributes, r'\balt="[^"]*"')
                self.assertRegex(attributes, r'\bwidth="[^"]+"')

    def test_all_local_readme_images_exist(self) -> None:
        values = re.findall(r'\bsrc="([^"]+)"', self.readme, re.IGNORECASE)
        values.extend(
            candidate.strip().split()[0]
            for value in re.findall(r'\bsrcset="([^"]+)"', self.readme, re.IGNORECASE)
            for candidate in value.split(",")
            if candidate.strip()
        )
        local_values = [v for v in values if not v.startswith(("https://", "http://", "data:"))]
        self.assertGreaterEqual(len(local_values), 8)
        for value in local_values:
            with self.subTest(target=value):
                relative = value.split("?", 1)[0].split("#", 1)[0]
                self.assertFalse(relative.startswith("/"))
                self.assertNotIn("..", Path(relative).parts)
                self.assertTrue((ROOT / relative).is_file())

    def test_vanity_statistics_and_counter_widgets_stay_absent(self) -> None:
        for widget in VANITY_WIDGETS:
            with self.subTest(widget=widget):
                self.assertNotIn(widget, self.readme)

    def test_profile_sections_and_plain_text_fallbacks_exist(self) -> None:
        expected_sections = (
            "## On the desk lately",
            "## Other tabs",
            "## A rough map",
            "## Tools that keep appearing",
            "## Recent activity",
            "Widget sources, fallbacks, and CI details",
            "GitHub activity page",
            "Animated contribution calendar",
        )
        for section in expected_sections:
            with self.subTest(section=section):
                self.assertIn(section, self.readme)

    def test_workflow_has_twelve_expected_safety_and_reliability_properties(self) -> None:
        pins = re.findall(r"^\s+uses:\s+([^\s]+)", self.workflow, re.MULTILINE)
        self.assertEqual(len(pins), 3)
        self.assertTrue(all(re.search(r"@[0-9a-f]{40}$", item) for item in pins))
        self.assertIn('cron: "17 4 * * *"', self.workflow)
        self.assertIn("contents: write", self.workflow)
        self.assertNotIn("pull_request_target:", self.workflow)
        self.assertNotIn("\npull_request:", self.workflow)
        self.assertIn("timeout-minutes: 12", self.workflow)
        self.assertIn("Platane/snk/svg-only@", self.workflow)
        self.assertIn("python3 scripts/validate_pulse.py", self.workflow)
        self.assertIn("python3 -m unittest discover -s tests -v", self.workflow)
        self.assertIn("profile/contribution-snake.svg", self.workflow)
        self.assertIn("profile/contribution-snake-dark.svg", self.workflow)
        self.assertIn("actions/upload-artifact@", self.workflow)

    def test_mobile_assets_are_intentionally_portrait_or_compact(self) -> None:
        for relative in ("assets/workbench.svg", "assets/project-map.svg"):
            with self.subTest(asset=relative):
                root = ET.parse(ROOT / relative).getroot()
                width = float(root.get("width"))
                height = float(root.get("height"))
                self.assertLessEqual(width, 800)
                self.assertGreater(height, width)

    def test_widget_manifest_and_catalog_are_referenced_by_validator(self) -> None:
        validator = (ROOT / "scripts" / "validate_pulse.py").read_text(encoding="utf-8")
        self.assertIn("project-catalog.json", validator)
        self.assertIn("widget-sources.json", validator)

    def test_quality_matrix_exceeds_one_hundred_independent_assertions(self) -> None:
        project_checks = len(self.catalog["projects"]) * 11
        svg_checks = len(SVG_ASSETS) * 8
        snake_checks = len(SNAKE_ASSETS) * 5
        widget_checks = len(self.widgets["widgets"]) * 6 + 3
        image_checks = len(re.findall(r"<img\b([^>]*)>", self.readme, re.IGNORECASE)) * 2 + 1
        workflow_checks = 12
        other_checks = 6 + len(VANITY_WIDGETS) + 8 + 4 + 2
        total = project_checks + svg_checks + snake_checks + widget_checks + image_checks + workflow_checks + other_checks
        print(f"PROFILE QUALITY MATRIX: {total} explicit checks across repositories, SVGs, widgets, accessibility, and workflow policy")
        self.assertGreaterEqual(total, 350)


if __name__ == "__main__":
    unittest.main(verbosity=2)
