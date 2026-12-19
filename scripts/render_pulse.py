#!/usr/bin/env python3
"""Render deterministic, GitHub-safe dark/light SVGs from a saved evidence snapshot."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import tempfile
from html import escape
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

PALETTES = {
    "dark": {
        "background": "#0b1220",
        "panel": "#121e30",
        "panel_alt": "#17263a",
        "border": "#2a3b52",
        "text": "#f0f5fb",
        "muted": "#a4b4c7",
        "subtle": "#72869e",
        "accent": "#79dec9",
        "success": "#39c994",
        "failure": "#ff747b",
        "running": "#f0bc68",
        "neutral": "#92a6bc",
        "unknown": "#a78bfa",
    },
    "light": {
        "background": "#f7f9fc",
        "panel": "#ffffff",
        "panel_alt": "#edf2f8",
        "border": "#d7e0eb",
        "text": "#172338",
        "muted": "#52647b",
        "subtle": "#718198",
        "accent": "#087e72",
        "success": "#087c52",
        "failure": "#bd303b",
        "running": "#94600b",
        "neutral": "#52647b",
        "unknown": "#6844b8",
    },
}

STATE_LABELS = {
    "success": "PASS",
    "failure": "FAIL",
    "running": "RUNNING",
    "cancelled": "CANCELLED",
    "neutral": "NEUTRAL",
    "no_signal": "NO SIGNAL",
    "unknown": "UNKNOWN",
}


def read_snapshot(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as stream:
        data = json.load(stream)
    if data.get("schema_version") != 1 or not isinstance(data.get("projects"), list):
        raise ValueError("Invalid pulse snapshot")
    if len(data["projects"]) > 12:
        raise ValueError("Snapshot contains more than 12 projects")
    return data


def summarize(projects: list[dict[str, Any]]) -> dict[str, int]:
    result = {"success": 0, "failure": 0, "running": 0, "no_signal": 0, "unknown": 0}
    for project in projects:
        state = project.get("ci", {}).get("state", "unknown")
        if state not in result:
            state = "unknown"
        result[state] += 1
    return result


def date_label(value: Any) -> str:
    if not isinstance(value, str) or len(value) < 10:
        return "NO DATA"
    return value[:10]


def safe_text(value: Any, limit: int = 64) -> str:
    text = str(value or "").strip()
    if len(text) > limit:
        text = text[: limit - 1] + "…"
    return escape(text, quote=True)


def render_svg(snapshot: dict[str, Any], theme: str = "dark") -> str:
    if theme not in PALETTES:
        raise ValueError("theme must be dark or light")
    palette = PALETTES[theme]
    projects = snapshot.get("projects", [])
    summary = summarize(projects)
    count = len(projects)
    height = max(470, 330 + count * 74 + 56)
    evidence = count - summary["no_signal"] - summary["unknown"]
    out: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="{height}" viewBox="0 0 1240 {height}" role="img" aria-labelledby="title desc">',
        "<title id=\"title\">Engineering Proof Ledger</title>",
        "<desc id=\"desc\">Latest public default-branch CI signal, commit date, release evidence, and data freshness for curated KernelGhost projects.</desc>",
        f'<rect x="0" y="0" width="1240" height="{height}" rx="22" fill="{palette["background"]}"/>',
        f'<rect x="0" y="0" width="7" height="{height}" rx="3" fill="{palette["accent"]}"/>',
        f'<text x="48" y="48" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="12" font-weight="700" letter-spacing="3" fill="{palette["accent"]}">KERNELGHOST / PROFILE ENGINEERING</text>',
        f'<text x="48" y="94" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="33" font-weight="700" fill="{palette["text"]}">Engineering Proof Ledger</text>',
        f'<text x="50" y="124" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="14" fill="{palette["muted"]}">Default-branch CI · commit movement · published releases · source freshness</text>',
        f'<text x="1190" y="87" text-anchor="end" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="12" font-weight="700" fill="{palette["muted"]}">{evidence}/{count} WITH CI EVIDENCE</text>',
        f'<text x="1190" y="108" text-anchor="end" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="10" letter-spacing="1.2" fill="{palette["subtle"]}">PUBLIC REPOSITORIES ONLY</text>',
    ]

    metric_items = [
        ("PASS", summary["success"], palette["success"]),
        ("FAIL", summary["failure"], palette["failure"]),
        ("RUNNING", summary["running"], palette["running"]),
        ("NO SIGNAL", summary["no_signal"], palette["neutral"]),
    ]
    metric_x = [48, 342, 636, 930]
    for (label, value, color), x in zip(metric_items, metric_x):
        out.extend([
            f'<rect x="{x}" y="151" width="262" height="82" rx="12" fill="{palette["panel"]}" stroke="{palette["border"]}"/>',
            f'<rect x="{x}" y="151" width="4" height="82" rx="2" fill="{color}"/>',
            f'<text x="{x + 20}" y="180" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="11" font-weight="700" letter-spacing="1.3" fill="{palette["muted"]}">{label}</text>',
            f'<text x="{x + 20}" y="215" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="27" font-weight="700" fill="{palette["text"]}">{value}</text>',
        ])

    header_y = 275
    out.extend([
        f'<text x="54" y="{header_y}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="10" font-weight="700" letter-spacing="1.4" fill="{palette["subtle"]}">PROJECT</text>',
        f'<text x="440" y="{header_y}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="10" font-weight="700" letter-spacing="1.4" fill="{palette["subtle"]}">LATEST CI</text>',
        f'<text x="755" y="{header_y}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="10" font-weight="700" letter-spacing="1.4" fill="{palette["subtle"]}">DEFAULT-BRANCH COMMIT</text>',
        f'<text x="985" y="{header_y}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="10" font-weight="700" letter-spacing="1.4" fill="{palette["subtle"]}">LATEST RELEASE</text>',
    ])

    for index, project in enumerate(projects):
        y = 291 + index * 74
        ci = project.get("ci") or {}
        state = ci.get("state", "unknown")
        state_color = {
            "success": palette["success"],
            "failure": palette["failure"],
            "running": palette["running"],
            "cancelled": palette["neutral"],
            "neutral": palette["neutral"],
            "no_signal": palette["neutral"],
            "unknown": palette["unknown"],
        }.get(state, palette["unknown"])
        state_label = STATE_LABELS.get(state, "UNKNOWN")
        commit = project.get("last_commit") or {}
        release = project.get("release") or {}
        source_state = project.get("source_state", "unknown").upper()
        source_color = palette["accent"] if source_state == "LIVE" else (
            palette["running"] if source_state == "CACHED" else palette["unknown"]
        )
        repo_name = safe_text(project.get("repo", ""), 48)
        display_name = safe_text(project.get("name", project.get("repo", "Unknown")), 34)
        branch_date = date_label(commit.get("date"))
        commit_sha = safe_text(str(commit.get("sha") or "")[:8] or "—", 12)
        release_tag = safe_text(release.get("tag") or "NO RELEASE", 24)
        release_date = date_label(release.get("published_at")) if release else ""
        ci_date = date_label(ci.get("updated_at"))
        ci_name = safe_text(ci.get("workflow") or ci.get("source") or "No verified run", 28)
        out.extend([
            f'<rect x="40" y="{y}" width="1160" height="62" rx="10" fill="{palette["panel"]}" stroke="{palette["border"]}"/>',
            f'<text x="58" y="{y + 25}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="15" font-weight="700" fill="{palette["text"]}">{display_name}</text>',
            f'<text x="58" y="{y + 45}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="10" fill="{palette["subtle"]}">{repo_name}</text>',
            f'<rect x="440" y="{y + 14}" width="104" height="24" rx="12" fill="{state_color}" fill-opacity="0.14" stroke="{state_color}" stroke-opacity="0.65"/>',
            f'<text x="492" y="{y + 30}" text-anchor="middle" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="10" font-weight="700" letter-spacing="0.7" fill="{state_color}">{state_label}</text>',
            f'<text x="556" y="{y + 25}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="11" fill="{palette["text"]}">{ci_date}</text>',
            f'<text x="556" y="{y + 44}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="9" fill="{palette["subtle"]}">{ci_name}</text>',
            f'<text x="755" y="{y + 27}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="12" font-weight="600" fill="{palette["text"]}">{branch_date}</text>',
            f'<text x="755" y="{y + 45}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="10" fill="{palette["subtle"]}">{commit_sha}</text>',
            f'<text x="985" y="{y + 27}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="12" font-weight="600" fill="{palette["text"]}">{release_tag}</text>',
            f'<text x="985" y="{y + 45}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="10" fill="{palette["subtle"]}">{release_date or "No published release observed"}</text>',
            f'<text x="1180" y="{y + 37}" text-anchor="end" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="9" font-weight="700" letter-spacing="0.6" fill="{source_color}">{safe_text(source_state, 10)}</text>',
        ])

    footer_y = height - 20
    out.extend([
        f'<path d="M40 {height - 43}H1200" stroke="{palette["border"]}"/>',
        f'<text x="48" y="{footer_y}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="10" fill="{palette["subtle"]}">Latest visible evidence only · no quality score · API failures preserve the last good snapshot</text>',
        f'<text x="1190" y="{footer_y}" text-anchor="end" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Inter, Roboto, 'Helvetica Neue', sans-serif" font-size="10" fill="{palette["subtle"]}">GITHUB REST / SNAPSHOT V1</text>',
        "</svg>",
    ])
    return "\n".join(out) + "\n"


def atomic_text_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def render(snapshot: dict[str, Any], output_dir: Path, readme_path: Path | None = None) -> str:
    dark = render_svg(snapshot, "dark")
    light = render_svg(snapshot, "light")
    dark_path = output_dir / "engineering-pulse-dark.svg"
    light_path = output_dir / "engineering-pulse-light.svg"
    atomic_text_write(dark_path, dark)
    atomic_text_write(light_path, light)
    digest = hashlib.sha256((dark + light).encode("utf-8")).hexdigest()[:12]
    if readme_path is not None:
        content = readme_path.read_text(encoding="utf-8")
        for filename in ("engineering-pulse-dark.svg", "engineering-pulse-light.svg"):
            pattern = re.compile(rf"(profile/{re.escape(filename)}\?v=)[A-Za-z0-9_-]+")
            content, count = pattern.subn(rf"\g<1>{digest}", content)
            if count != 1:
                raise ValueError(f"Expected exactly one cache-versioned README reference to {filename}; found {count}")
        atomic_text_write(readme_path, content)
    return digest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=ROOT / "profile" / "pulse-data.json")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "profile")
    parser.add_argument("--readme", type=Path, default=None)
    parser.add_argument("--no-readme", action="store_true")
    args = parser.parse_args()
    snapshot = read_snapshot(args.input)
    readme = None if args.no_readme else (args.readme or ROOT / "README.md")
    digest = render(snapshot, args.output_dir, readme)
    print(f"Rendered {len(snapshot['projects'])} projects; content fingerprint {digest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
