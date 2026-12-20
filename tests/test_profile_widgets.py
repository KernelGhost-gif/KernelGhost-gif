#!/usr/bin/env python3
"""Regression tests for generated animated profile widgets."""

from __future__ import annotations

from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from prepare_profile_widgets import prepare_svg_text

SVG_NS = "http://www.w3.org/2000/svg"


class PrepareProfileWidgetTests(unittest.TestCase):
    def setUp(self) -> None:
        self.caterpillar = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 192">'
            '<style>.c{animation:move 3s infinite}'
            '@media (prefers-reduced-motion: reduce){*{animation:none!important}}</style>'
            '<rect x="0" y="0" width="10" height="10"/>'
            '</svg>'
        )
        self.pet = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="200" viewBox="0 0 480 200" '
            'aria-label="Glitch the cat">'
            '<rect x="0" y="0" width="480" height="200"/>'
            '<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -4;0 0" '
            'dur="2s" repeatCount="indefinite"/></g>'
            '<a href="https://example.com"><text x="10" y="10">External credit</text></a>'
            '</svg>'
        )

    def test_adds_accessible_title_and_description(self) -> None:
        result = prepare_svg_text(self.caterpillar, "Commit caterpillar", "It eats contribution cells.")
        root = ET.fromstring(result)
        self.assertEqual(root.get("role"), "img")
        self.assertEqual(root.get("aria-labelledby"), "widget-title widget-desc")
        self.assertEqual(root.find(f"{{{SVG_NS}}}title").text, "Commit caterpillar")
        self.assertEqual(root.find(f"{{{SVG_NS}}}desc").text, "It eats contribution cells.")

    def test_pet_external_credit_link_is_removed(self) -> None:
        result = prepare_svg_text(self.pet, "Glitch", "A commit cat.")
        root = ET.fromstring(result)
        self.assertFalse(any(node.tag.rsplit("}", 1)[-1] == "a" for node in root.iter()))
        self.assertFalse(any("href" in key.lower() for node in root.iter() for key in node.attrib))

    def test_pet_keeps_its_pixel_animation(self) -> None:
        result = prepare_svg_text(self.pet, "Glitch", "A commit cat.")
        root = ET.fromstring(result)
        tags = {node.tag.rsplit("}", 1)[-1] for node in root.iter()}
        self.assertIn("animateTransform", tags)

    def test_adds_reduced_motion_fallback_when_missing(self) -> None:
        source = self.pet.replace(
            '<a href="https://example.com"><text x="10" y="10">External credit</text></a>',
            "",
        )
        result = prepare_svg_text(source, "Glitch", "A commit cat.")
        self.assertIn("prefers-reduced-motion", result)

    def test_preserves_existing_reduced_motion_rule(self) -> None:
        result = prepare_svg_text(self.caterpillar, "Commit caterpillar", "It eats contribution cells.")
        self.assertEqual(result.count("prefers-reduced-motion"), 1)

    def test_rejects_non_svg_document(self) -> None:
        with self.assertRaises(ValueError):
            prepare_svg_text("<html/>", "Bad", "Not SVG.")

    def test_rejects_script_elements(self) -> None:
        source = self.pet.replace("<rect", "<script>alert(1)</script><rect", 1)
        with self.assertRaises(ValueError):
            prepare_svg_text(source, "Glitch", "A commit cat.")

    def test_rejects_event_handler_attributes(self) -> None:
        source = self.pet.replace('<rect x="0"', '<rect onclick="alert(1)" x="0"', 1)
        with self.assertRaises(ValueError):
            prepare_svg_text(source, "Glitch", "A commit cat.")

    def test_requires_a_viewbox(self) -> None:
        source = self.pet.replace('viewBox="0 0 480 200"', "")
        with self.assertRaises(ValueError):
            prepare_svg_text(source, "Glitch", "A commit cat.")


