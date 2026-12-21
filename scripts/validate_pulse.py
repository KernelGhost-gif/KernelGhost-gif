#!/usr/bin/env python3
"""Validate profile data, GitHub-safe SVG output, workflow hardening, and README wiring."""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SVG_NS = "{http://www.w3.org/2000/svg}"
FORBIDDEN_TAGS = {"script", "foreignObject", "iframe", "object", "embed", "image", "use", "animate", "set"}
ALLOWED_TAGS = {"svg", "title", "desc", "defs", "g", "rect", "text", "tspan", "path", "line", "circle", "ellipse", "linearGradient", "radialGradient", "stop", "pattern", "filter", "feDropShadow", "clipPath", "mask"}


def fail(message: str) -> None:
    raise SystemExit(f"VALIDATION FAILED: {message}")


def validate_svg(path: Path) -> None:
    try:
        tree = ET.parse(path)
    except (ET.ParseError, OSError) as error:
        fail(f"{path}: invalid XML: {error}")
    root = tree.getroot()
    if root.tag != SVG_NS + "svg":
        fail(f"{path}: root element is not SVG")
    if not root.get("viewBox") or root.get("role") != "img":
        fail(f"{path}: missing viewBox or accessible image role")
    tags = 0
    for node in root.iter():
        local_name = node.tag.rsplit("}", 1)[-1]
        tags += 1
        if local_name in FORBIDDEN_TAGS or local_name not in ALLOWED_TAGS:
            fail(f"{path}: unsupported or unsafe SVG element {local_name!r}")
        if local_name == "title" and not (node.text or "").strip():
            fail(f"{path}: empty SVG title")
        if local_name == "desc" and not (node.text or "").strip():
            fail(f"{path}: empty SVG description")
        for attribute, value in node.attrib.items():
            local_attribute = attribute.rsplit("}", 1)[-1].lower()
            if local_attribute.startswith("on") or local_attribute in {"href", "xlink"}:
                fail(f"{path}: unsafe SVG attribute {attribute!r}")
            if local_attribute == "xmlns":
                if value not in {"http://www.w3.org/2000/svg", "http://www.w3.org/1999/xlink"}:
                    fail(f"{path}: unexpected XML namespace")
            elif re.search(r"https?://|javascript:|data:", value, re.IGNORECASE):
                fail(f"{path}: external or executable reference in SVG")
            if "url(" in value and not re.search(r"url\(#[A-Za-z0-9_.-]+\)", value):
                fail(f"{path}: non-local SVG resource reference")
            if local_attribute == "style" and re.search(r"@import|expression\s*\(|javascript:", value, re.IGNORECASE):
                fail(f"{path}: unsafe SVG style value")
    if tags < 10:
        fail(f"{path}: unexpectedly small SVG")


def validate_workflow(root: Path) -> None:
    workflow_dir = root / ".github" / "workflows"
    workflows = sorted(workflow_dir.glob("*.yml")) + sorted(workflow_dir.glob("*.yaml"))
    if [path.name for path in workflows] != ["profile-pulse.yml"]:
        fail(f"expected only profile-pulse.yml, found {[path.name for path in workflows]}")
    path = workflows[0]
    text = path.read_text(encoding="utf-8")
    uses = re.findall(r"^\s+uses:\s+([^\s]+)", text, re.MULTILINE)
    if not uses:
        fail("workflow has no pinned actions")
    for reference in uses:
        if not re.search(r"@[0-9a-f]{40}$", reference):
            fail(f"action is not pinned to a full commit SHA: {reference}")
    if not re.search(r"^permissions:\s*\n\s+contents:\s+write\s*$", text, re.MULTILINE):
        fail("workflow must grant only the required contents: write permission")
    if "pull_request:" in text or "pull_request_target:" in text:
        fail("workflow must not run write-capable collector code on pull requests")
    if "STREAK_STATS_TOKEN" in text or "PROFILE_STATS_TOKEN" in text:
        fail("legacy external statistics tokens remain referenced")
    for output_path in (
        "profile/cache.json",
        "profile/pulse-data.json",
        "profile/engineering-pulse-dark.svg",
        "profile/engineering-pulse-light.svg",
    ):
        if output_path in text.split("paths:", 1)[-1].split("concurrency:", 1)[0]:
            fail(f"generated output can trigger the workflow recursively: {output_path}")
    try:
        subprocess.run(
            ["ruby", "-e", "require 'yaml'; YAML.load_file(ARGV.fetch(0))", str(path)],
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError:
        print("NOTE: Ruby YAML parser unavailable; action pin and workflow policy checks still ran.")
    except subprocess.CalledProcessError as error:
        fail("workflow YAML parse failed: " + (error.stderr or error.stdout or "").strip())


def validate_readme_assets(root: Path, readme: str) -> None:
    """Ensure local README image targets exist and image tags have alt text."""
    for attributes in re.findall(r'<img\b([^>]*)>', readme, re.IGNORECASE):
        if not re.search(r'\balt="[^"]*"', attributes, re.IGNORECASE):
            fail("README contains an image without an alt attribute")

    def check_target(target: str) -> None:
        target = target.strip()
        if not target or target.startswith(("https://", "http://", "data:")):
            return
        relative = target.split("?", 1)[0].split("#", 1)[0]
        if relative.startswith("/") or ".." in Path(relative).parts:
            fail(f"README contains an unsafe local asset path: {relative}")
        if not (root / relative).is_file():
            fail(f"README references a missing local asset: {relative}")

    for value in re.findall(r'\bsrc="([^"]+)"', readme, re.IGNORECASE):
        check_target(value)

    for value in re.findall(r'\bsrcset="([^"]+)"', readme, re.IGNORECASE):
        for candidate in value.split(","):
            target = candidate.strip().split()[0] if candidate.strip() else ""
            check_target(target)


def validate_profile_metadata(root: Path, readme: str) -> None:
    """Validate the user-facing project catalogue and third-party widget manifest."""
    catalog_path = root / "profile" / "project-catalog.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    projects = catalog.get("projects", [])
    if catalog.get("schema_version") != 1 or catalog.get("owner") != "KernelGhost-gif":
        fail("invalid profile project catalogue header")
    if len(projects) < 20:
        fail("profile project catalogue is unexpectedly small")
    slugs = [str(item.get("repo", "")) for item in projects]
    if len({slug.casefold() for slug in slugs}) != len(slugs):
        fail("profile project catalogue contains duplicate repositories")
    areas = {
        "systems", "testing", "security", "android", "languages", "tooling",
        "distributed", "debugging", "ai", "simulation", "hardware",
    }
    for item in projects:
        repo = str(item.get("repo", ""))
        name = str(item.get("name", ""))
        summary = str(item.get("summary", ""))
        expected_url = f"https://github.com/KernelGhost-gif/{repo}"
        if not re.fullmatch(r"[A-Za-z0-9._-]+", repo):
            fail(f"invalid project repository slug: {repo}")
        if item.get("area") not in areas:
            fail(f"unknown project area for {repo}")
        if not 20 <= len(summary) <= 120:
            fail(f"project summary length is invalid for {repo}")
        if re.search(r"\b(best|leading|world-class|award-winning|number one)\b", summary, re.IGNORECASE):
            fail(f"promotional wording is not allowed in the project catalogue: {repo}")
        if item.get("url") != expected_url or expected_url not in readme:
            fail(f"project link is missing or non-canonical: {repo}")
        markdown_link = f"[{name}](" in readme
        html_link = f'<a href="{expected_url}">{name}</a>' in readme
        if not (markdown_link or html_link):
            fail(f"project label is missing from README: {name}")

    widget_path = root / "profile" / "widget-sources.json"
    manifest = json.loads(widget_path.read_text(encoding="utf-8"))
    widgets = manifest.get("widgets", [])
    if manifest.get("schema_version") != 1 or len(widgets) < 5:
        fail("invalid or incomplete widget source manifest")
    widget_ids = [str(item.get("id", "")) for item in widgets]
    if len(set(widget_ids)) != len(widget_ids):
        fail("widget source manifest contains duplicate IDs")
    for widget in widgets:
        for field in ("id", "provider", "purpose", "fallback"):
            if not str(widget.get(field, "")).strip():
                fail(f"widget manifest entry is missing {field}")
        url = str(widget.get("url", ""))
        if not url.startswith("https://") or url not in readme:
            fail(f"widget source is not linked from the README: {widget.get('id')}")

    validate_animated_widget(root / "profile" / "commit-caterpillar.svg", "style")
    validate_animated_widget(root / "profile" / "commit-pet.svg", "animateTransform")


def validate_animated_widget(path: Path, required_feature: str) -> None:
    """Validate generated CSS/SMIL widget SVGs without disabling their animation."""
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as error:
        fail(f"{path}: invalid animated widget SVG: {error}")
    if root.tag != SVG_NS + "svg":
        fail(f"{path}: root element is not SVG")
    if not root.get("viewBox") or root.get("role") != "img" or not root.get("aria-labelledby"):
        fail(f"{path}: missing viewBox or accessible image semantics")
    nodes = list(root.iter())
    names = [node.tag.rsplit("}", 1)[-1] for node in nodes]
    if not any(name == "title" and (node.text or "").strip() for name, node in zip(names, nodes)):
        fail(f"{path}: accessible title is missing")
    if not any(name == "desc" and (node.text or "").strip() for name, node in zip(names, nodes)):
        fail(f"{path}: accessible description is missing")
    forbidden = {"script", "foreignObject", "iframe", "object", "embed", "image", "use", "set"}
    for node in nodes:
        name = node.tag.rsplit("}", 1)[-1]
        if name in forbidden:
            fail(f"{path}: unsafe SVG element {name!r}")
        for attribute, value in node.attrib.items():
            local = attribute.rsplit("}", 1)[-1].lower()
            if local.startswith("on") or local in {"href", "xlink"}:
                fail(f"{path}: unsafe SVG attribute {attribute!r}")
            if re.search(r"javascript:|@import|url\(\s*https?://", value, re.IGNORECASE):
                fail(f"{path}: unsafe SVG attribute value")
        if name == "style":
            style_text = node.text or ""
            if "prefers-reduced-motion" not in style_text:
                fail(f"{path}: reduced-motion fallback is missing")
            if re.search(r"javascript:|@import|url\(\s*https?://", style_text, re.IGNORECASE):
                fail(f"{path}: unsafe widget CSS")
    if required_feature == "style":
        styles = [node.text or "" for node in nodes if node.tag.rsplit("}", 1)[-1] == "style"]
        if not styles or "@keyframes" not in "\n".join(styles):
            fail(f"{path}: commit eater CSS animation is missing")
        combined_text = " ".join(node.text or "" for node in nodes)
        if "commits eaten" not in combined_text:
            fail(f"{path}: commit eater counter is missing")
    elif required_feature not in names:
        fail(f"{path}: expected animation element {required_feature!r} is missing")


def validate_repository(root: Path) -> None:
    config = json.loads((root / "profile" / "projects.json").read_text(encoding="utf-8"))
    projects = config.get("projects", [])
    if config.get("schema_version") != 1 or not 1 <= len(projects) <= 12:
        fail("invalid projects.json schema or project count")
    owner = config.get("owner")
    for project in projects:
        if project.get("repo", "").split("/", 1)[0].lower() != str(owner).lower():
            fail("project allowlist crosses the profile owner boundary")

    snapshot_path = root / "profile" / "pulse-data.json"
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    if snapshot.get("schema_version") != 1 or len(snapshot.get("projects", [])) != len(projects):
        fail("pulse-data.json does not match the configured project allowlist")
    for project in snapshot["projects"]:
        if project.get("ci", {}).get("state") not in {
            "success", "failure", "running", "cancelled", "neutral", "no_signal", "unknown"
        }:
            fail(f"invalid CI state for {project.get('repo')}")

    cache = json.loads((root / "profile" / "cache.json").read_text(encoding="utf-8"))
    if cache.get("schema_version") != 1 or not isinstance(cache.get("entries"), dict):
        fail("invalid atomic cache schema")

    dark = root / "profile" / "engineering-pulse-dark.svg"
    light = root / "profile" / "engineering-pulse-light.svg"
    validate_svg(dark)
    validate_svg(light)
    if dark.read_bytes() == light.read_bytes():
        fail("dark and light variants must not be identical")

    metrics_dark = root / "profile" / "project-metrics-dark.svg"
    metrics_light = root / "profile" / "project-metrics-light.svg"
    validate_svg(metrics_dark)
    validate_svg(metrics_light)
    if metrics_dark.read_bytes() == metrics_light.read_bytes():
        fail("project metrics dark and light variants must not be identical")
    metrics_digest = hashlib.sha256(
        (metrics_dark.read_text(encoding="utf-8") + metrics_light.read_text(encoding="utf-8")).encode("utf-8")
    ).hexdigest()[:12]
    for filename in ("project-metrics-dark.svg", "project-metrics-light.svg"):
        if f"profile/{filename}?v={metrics_digest}" not in readme:
            fail(f"README cache fingerprint does not match {filename}")

    readme = (root / "README.md").read_text(encoding="utf-8")
    validate_readme_assets(root, readme)
    validate_profile_metadata(root, readme)
    if "<picture>" not in readme or "prefers-color-scheme: light" not in readme:
        fail("README does not provide a dark/light picture source")
    for local_asset in (
        "assets/arcade-header.svg",
        "assets/project-constellation.svg",
        "profile/commit-caterpillar.svg",
        "profile/commit-pet.svg",
        "profile/project-metrics-dark.svg",
        "profile/project-metrics-light.svg",
    ):
        if local_asset not in readme:
            fail(f"README is missing expected local asset reference: {local_asset}")
    if "hits.sh/github.com/KernelGhost-gif.svg" not in readme:
        fail("README is missing the Hits.sh profile-view counter")
    if "komarev.com/ghpvc/" in readme:
        fail("README still references the intermittently failing Komarev image proxy endpoint")
    if "include_all_commits=true" in readme:
        fail("README stats card still requests the fragile all-time commit endpoint")
    if "github-profile-trophy.vercel.app/" in readme:
        fail("README still references the broken external trophy image")
    for widget_url in (
        "github-readme-stats.vercel.app/api?username=",
        "github-readme-stats.vercel.app/api/top-langs/",
        "streak-stats.demolab.com?user=",
        "img.shields.io/github/followers/KernelGhost-gif",
        "profile/project-metrics-dark.svg",
    ):
        if widget_url not in readme:
            fail(f"README is missing expected dynamic widget: {widget_url}")
    if re.search(r"(?m)<\s*/?\s*table\b|^\|(?:\s*:?-{3,}:?\s*\|)+", readme, re.IGNORECASE):
        fail("README must use responsive, table-free layout blocks")
    if "streak-black.svg" in readme:
        fail("README still references the retired streak card")
    digest = hashlib.sha256((dark.read_text(encoding="utf-8") + light.read_text(encoding="utf-8")).encode("utf-8")).hexdigest()[:12]
    for filename in ("engineering-pulse-dark.svg", "engineering-pulse-light.svg"):
        if f"profile/{filename}?v={digest}" not in readme:
            fail(f"README cache fingerprint does not match {filename}")

    validate_svg(root / "assets" / "arcade-header.svg")
    validate_svg(root / "assets" / "project-constellation.svg")

    validate_workflow(root)
    print(
        f"VALID: {len(projects)} projects, {len(snapshot['projects']) + 8} SVG assets, "
        "XML safety, light/dark pairing, cache fingerprint, workflow permissions, and pinned actions"
    )


def main() -> int:
    validate_repository(ROOT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
