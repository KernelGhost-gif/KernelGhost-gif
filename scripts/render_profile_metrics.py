#!/usr/bin/env python3
"""Render compact, local profile metrics from the public repository snapshot."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Any

PALETTES = {
    "dark": {
        "background": "#0d1422",
        "panel": "#15243a",
        "border": "#32465f",
        "text": "#f2f5f8",
        "muted": "#aab9c9",
        "subtle": "#7890a7",
        "accents": ("#8fd8bf", "#8ac7ff", "#e9bd63", "#d7a6ef"),
    },
    "light": {
        "background": "#f5f2e9",
        "panel": "#fffdf7",
        "border": "#d6d0c2",
        "text": "#182b40",
        "muted": "#53677b",
        "subtle": "#748395",
        "accents": ("#247c63", "#286caa", "#9b6a14", "#77509b"),
    },
}
VALID_STATES = {"success", "failure", "running", "cancelled", "neutral", "no_signal", "unknown"}


def read_snapshot(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ValueError(f"Cannot read project snapshot: {error}") from error
    if data.get("schema_version") != 1 or not isinstance(data.get("projects"), list):
        raise ValueError("Invalid project snapshot schema")
    if len(data["projects"]) > 12:
        raise ValueError("Project snapshot exceeds the configured 12-project limit")
    return data


def summarize(snapshot: dict[str, Any]) -> dict[str, int]:
    projects = snapshot.get("projects")
    if not isinstance(projects, list) or len(projects) > 12:
        raise ValueError("projects must be a list containing at most 12 entries")
    counts = {state: 0 for state in VALID_STATES}
    for project in projects:
        if not isinstance(project, dict):
            raise ValueError("each project entry must be an object")
        ci = project.get("ci") or {}
        state = str(ci.get("state") or "unknown")
        if state not in VALID_STATES:
            state = "unknown"
        counts[state] += 1
    return {
        "monitored": len(projects),
        "passing": counts["success"],
        "running": counts["running"],
        "other": len(projects) - counts["success"] - counts["running"],
    }


def render_svg(snapshot: dict[str, Any], theme: str = "dark") -> str:
    if theme not in PALETTES:
        raise ValueError("theme must be dark or light")
    metrics = summarize(snapshot)
    palette = PALETTES[theme]
    labels = (
        ("PROJECTS MONITORED", metrics["monitored"], "Curated public repositories"),
        ("PASSING", metrics["passing"], "Latest visible CI signal"),
        ("RUNNING", metrics["running"], "Queued or in-progress checks"),
        ("OTHER STATES", metrics["other"], "Failed, skipped or no signal"),
    )
    positions = (36, 330, 624, 918)
    accent = palette["accents"]
    out = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="310" viewBox="0 0 1200 310" role="img" aria-labelledby="title desc">',
        '<title id="title">KernelGhost project signals</title>',
        '<desc id="desc">A locally generated summary of the latest visible CI status for selected public repositories. It shows the number monitored, passing, running and in other states.</desc>',
        f'<rect width="1200" height="310" rx="18" fill="{palette["background"]}"/>',
        f'<rect x="1" y="1" width="1198" height="308" rx="17" fill="none" stroke="{palette["border"]}" stroke-width="2"/>',
        f'<text x="38" y="42" font-family="Arial, Helvetica, sans-serif" font-size="11" font-weight="700" letter-spacing="2.6" fill="{accent[0]}">KERNELGHOST / ENGINEERING SNAPSHOT</text>',
        f'<text x="38" y="78" font-family="Arial, Helvetica, sans-serif" font-size="26" font-weight="700" fill="{palette["text"]}">Project signals, not vanity scores</text>',
        f'<text x="38" y="103" font-family="Arial, Helvetica, sans-serif" font-size="13" fill="{palette["muted"]}">Latest visible default-branch CI state across the selected public repositories.</text>',
    ]
    for index, (label, value, detail) in enumerate(labels):
        x = positions[index]
        color = accent[index]
        out.extend([
            f'<rect x="{x}" y="130" width="246" height="116" rx="12" fill="{palette["panel"]}" stroke="{palette["border"]}" stroke-width="1.2"/>',
            f'<rect x="{x}" y="130" width="5" height="116" rx="2.5" fill="{color}"/>',
            f'<text x="{x + 20}" y="157" font-family="Arial, Helvetica, sans-serif" font-size="10" font-weight="700" letter-spacing="1.2" fill="{palette["muted"]}">{label}</text>',
            f'<text x="{x + 20}" y="207" font-family="Arial, Helvetica, sans-serif" font-size="42" font-weight="800" fill="{color}">{value}</text>',
            f'<text x="{x + 20}" y="229" font-family="Arial, Helvetica, sans-serif" font-size="10" fill="{palette["subtle"]}">{detail}</text>',
        ])
    out.extend([
        f'<path d="M38 267H1162" stroke="{palette["border"]}"/>',
        f'<text x="38" y="290" font-family="Arial, Helvetica, sans-serif" font-size="10" fill="{palette["subtle"]}">OTHER STATES includes failed, cancelled, neutral, no-signal and unknown results. It is not a quality rating.</text>',
        f'<text x="1162" y="290" text-anchor="end" font-family="Arial, Helvetica, sans-serif" font-size="10" fill="{palette["subtle"]}">GENERATED FROM PUBLIC GITHUB API DATA</text>',
        '</svg>',
    ])
    return "\n".join(out) + "\n"


def atomic_write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_path, path)
    finally:
        if os.path.exists(temp_path):
            os.unlink(temp_path)


def render(snapshot: dict[str, Any], output_dir: Path, readme_path: Path | None = None) -> str:
    dark_svg = render_svg(snapshot, "dark")
    light_svg = render_svg(snapshot, "light")
    atomic_write(output_dir / "project-metrics-dark.svg", dark_svg)
    atomic_write(output_dir / "project-metrics-light.svg", light_svg)
    digest = hashlib.sha256((dark_svg + light_svg).encode("utf-8")).hexdigest()[:12]
    if readme_path is not None:
        readme = readme_path.read_text(encoding="utf-8")
        for filename in ("project-metrics-dark.svg", "project-metrics-light.svg"):
            prefix = f"profile/{filename}?v="
            if readme.count(prefix) != 1:
                raise ValueError(f"Expected exactly one cache-versioned README reference for {filename}")
            start = readme.index(prefix)
            end = readme.find('"', start)
            if end < 0:
                raise ValueError(f"Malformed README image reference for {filename}")
            readme = readme[:start] + prefix + digest + readme[end:]
        atomic_write(readme_path, readme)
    return digest


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=Path("profile/pulse-data.json"))
    parser.add_argument("--output-dir", type=Path, default=Path("profile"))
    parser.add_argument("--readme", type=Path, default=None)
    args = parser.parse_args()
    snapshot = read_snapshot(args.input)
    digest = render(snapshot, args.output_dir, args.readme)
    summary = summarize(snapshot)
    print(
        "Rendered project metrics: "
        + ", ".join(f"{key}={value}" for key, value in summary.items())
        + f" (fingerprint {digest})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
