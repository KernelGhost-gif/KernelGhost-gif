#!/usr/bin/env python3
"""Prepare generated README widgets for accessible, safe GitHub embedding."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

SVG_NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG_NS)


def local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def prepare_svg_text(source: str, title: str, description: str, reduced_motion: bool = True) -> str:
    """Add accessible metadata, remove external links, and honor reduced motion."""
    try:
        root = ET.fromstring(source)
    except ET.ParseError as error:
        raise ValueError(f"Invalid SVG XML: {error}") from error

    if root.tag != f"{{{SVG_NS}}}svg":
        raise ValueError("Generated widget root must be an SVG element")
    if not root.get("viewBox"):
        raise ValueError("Generated widget must have a viewBox")

    forbidden = {"script", "foreignObject", "iframe", "object", "embed", "image", "use", "set"}
    for parent in list(root.iter()):
        for child in list(parent):
            # The Commit Pet renderer adds a clickable credit footer. README images
            # are non-interactive, so drop the link wrapper instead of retaining href.
            if local_name(child.tag) == "a":
                parent.remove(child)

    for node in root.iter():
        tag = local_name(node.tag)
        if tag in forbidden:
            raise ValueError(f"Unsafe SVG element: {tag}")
        for attribute, value in node.attrib.items():
            key = local_name(attribute).lower()
            if key.startswith("on"):
                raise ValueError(f"Event handler attribute is not allowed: {attribute}")
            if key in {"href", "xlink:href"}:
                raise ValueError(f"External or linked SVG references are not allowed: {attribute}")
            if re.search(r"javascript:|@import|url\(\s*https?://", value, re.IGNORECASE):
                raise ValueError(f"Unsafe SVG attribute value in {attribute}")

        if tag == "style" and node.text:
            if re.search(r"javascript:|@import|url\(\s*https?://", node.text, re.IGNORECASE):
                raise ValueError("Unsafe CSS in generated SVG")

    # Replace duplicate title/description nodes so IDs stay deterministic.
    for child in list(root):
        if local_name(child.tag) in {"title", "desc"}:
            root.remove(child)
    title_node = ET.Element(f"{{{SVG_NS}}}title", {"id": "widget-title"})
    title_node.text = title
    desc_node = ET.Element(f"{{{SVG_NS}}}desc", {"id": "widget-desc"})
    desc_node.text = description
    root.insert(0, title_node)
    root.insert(1, desc_node)

    root.set("role", "img")
    root.set("aria-labelledby", "widget-title widget-desc")
    root.attrib.pop("aria-label", None)
    root.set("width", root.get("width") or "100%")

    if reduced_motion:
        styles = [node for node in root.iter() if local_name(node.tag) == "style"]
        style_text = "\n".join(node.text or "" for node in styles)
        if "prefers-reduced-motion" not in style_text:
            style_node = ET.Element(f"{{{SVG_NS}}}style")
            style_node.text = (
                "@media (prefers-reduced-motion: reduce) { "
                "animate, animateTransform { display: none !important; } "
                "svg * { animation: none !important; } }"
            )
            root.insert(2, style_node)

    return ET.tostring(root, encoding="unicode", xml_declaration=True)


def prepare_file(path: Path, title: str, description: str, reduced_motion: bool = True) -> None:
    original = path.read_text(encoding="utf-8")
    prepared = prepare_svg_text(original, title, description, reduced_motion)
    ET.fromstring(prepared)
    path.write_text(prepared + "\n", encoding="utf-8")


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    prepare_file(
        root / "profile" / "commit-caterpillar.svg",
        "Commit caterpillar",
        "An animated commit-eating snake follows contribution cells and shows the number of commits eaten.",
    )
    prepare_file(
        root / "profile" / "commit-pet.svg",
        "Glitch the commit cat",
        "A pixel cat with a mood, level, contribution count and streak based on the public GitHub contribution calendar.",
    )
    print("Prepared commit caterpillar and pixel pet SVGs with accessible metadata and reduced-motion support.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
