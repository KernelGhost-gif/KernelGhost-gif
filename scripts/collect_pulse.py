#!/usr/bin/env python3
"""Collect public GitHub evidence with conditional requests and an atomic fallback cache."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
API = "https://api.github.com"
USER_AGENT = "KernelGhost-Profile-Engineering-Ledger/1.0"
MAX_PROJECTS = 12


def atomic_json_write(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    fd, temporary = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def load_json(path: Path, default: Any) -> Any:
    try:
        with path.open("r", encoding="utf-8") as stream:
            return json.load(stream)
    except FileNotFoundError:
        return default


def validate_config(config: dict[str, Any]) -> list[dict[str, str]]:
    if config.get("schema_version") != 1:
        raise ValueError("Unsupported profile/projects.json schema_version")
    owner = config.get("owner")
    projects = config.get("projects")
    if not isinstance(owner, str) or not re.fullmatch(r"[A-Za-z0-9-]+", owner):
        raise ValueError("Invalid owner in profile/projects.json")
    if not isinstance(projects, list) or not projects or len(projects) > MAX_PROJECTS:
        raise ValueError(f"projects must contain between 1 and {MAX_PROJECTS} entries")
    seen: set[str] = set()
    normalized: list[dict[str, str]] = []
    for item in projects:
        if not isinstance(item, dict):
            raise ValueError("Each project must be an object")
        repo = item.get("repo")
        name = item.get("name")
        if not isinstance(repo, str) or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
            raise ValueError(f"Invalid repository identifier: {repo!r}")
        if repo.split("/", 1)[0].lower() != owner.lower():
            raise ValueError(f"Out-of-scope repository owner in {repo!r}")
        if repo.lower() in seen:
            raise ValueError(f"Duplicate repository in project allowlist: {repo}")
        if not isinstance(name, str) or not name.strip() or len(name) > 64:
            raise ValueError(f"Invalid display name for {repo}")
        seen.add(repo.lower())
        normalized.append({"repo": repo, "name": name.strip()})
    return normalized


def _cached_result(cached: dict[str, Any] | None, state: str) -> tuple[Any, dict[str, Any], str]:
    if cached is not None and "data" in cached:
        return cached.get("data"), cached, "cached"
    return None, cached or {"data": None, "etag": None}, state


def fetch_json(url: str, cached: dict[str, Any] | None) -> tuple[Any, dict[str, Any], str]:
    """Return (JSON, cache record, freshness); never overwrite good data on a failed request."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": USER_AGENT,
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if cached and cached.get("etag"):
        headers["If-None-Match"] = cached["etag"]

    for attempt in range(3):
        request = urllib.request.Request(url, headers=headers, method="GET")
        try:
            with urllib.request.urlopen(request, timeout=15) as response:
                payload = json.loads(response.read().decode("utf-8"))
                record = {"data": payload, "etag": response.headers.get("ETag")}
                return payload, record, "live"
        except urllib.error.HTTPError as error:
            if error.code == 304 and cached is not None and "data" in cached:
                return cached["data"], cached, "live"
            if error.code == 404:
                return None, {"data": None, "etag": error.headers.get("ETag")}, "missing"
            if error.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(0.5 * (attempt + 1))
                continue
            return _cached_result(cached, "unknown")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError):
            if attempt < 2:
                time.sleep(0.5 * (attempt + 1))
                continue
            return _cached_result(cached, "unknown")
    return _cached_result(cached, "unknown")


def compact_source(key: str, data: Any) -> Any:
    """Keep only fields consumed by the profile compiler, not full REST payloads."""
    if not isinstance(data, dict):
        return data
    if key == "repository":
        return {field: data.get(field) for field in ("private", "default_branch")}
    if key == "commit":
        commit = data.get("commit") or {}
        return {
            "sha": data.get("sha"),
            "html_url": data.get("html_url"),
            "commit": {
                field: commit.get(field)
                for field in ("committer", "author", "message")
            },
        }
    if key == "runs":
        runs = data.get("workflow_runs") or []
        fields = ("status", "conclusion", "name", "path", "updated_at", "run_started_at", "html_url")
        return {"workflow_runs": [{field: run.get(field) for field in fields} for run in runs[:1]]}
    if key == "status":
        entries = data.get("statuses") or []
        latest = max(entries, key=lambda entry: str(entry.get("updated_at") or ""), default=None)
        fields = ("context", "updated_at", "target_url")
        return {
            "state": data.get("state"),
            "total_count": data.get("total_count"),
            "statuses": [{field: latest.get(field) for field in fields}] if latest else [],
        }
    if key == "release":
        return {
            field: data.get(field)
            for field in ("tag_name", "name", "published_at", "html_url")
        }
    return data


def get_source(
    repo_cache: dict[str, Any], key: str, url: str
) -> tuple[Any, str]:
    cached = repo_cache.get(key)
    data, record, state = fetch_json(url, cached)
    if data is not None:
        compacted = compact_source(key, data)
        record = dict(record)
        record["data"] = compacted
        data = compacted
        if state in ("live", "missing") or cached is not None:
            repo_cache[key] = record
    elif state == "missing":
        repo_cache[key] = record
    return data, state


def map_run(run: dict[str, Any]) -> dict[str, Any]:
    status = str(run.get("status") or "")
    conclusion = str(run.get("conclusion") or "")
    if status in ("queued", "in_progress", "waiting", "pending", "requested"):
        state = "running"
    elif status == "completed":
        if conclusion == "success":
            state = "success"
        elif conclusion in ("failure", "timed_out", "action_required"):
            state = "failure"
        elif conclusion == "cancelled":
            state = "cancelled"
        elif conclusion in ("neutral", "skipped"):
            state = "neutral"
        else:
            state = "unknown"
    else:
        state = "unknown"
    return {
        "state": state,
        "workflow": run.get("name") or run.get("path") or "GitHub Actions",
        "updated_at": run.get("updated_at") or run.get("run_started_at"),
        "url": run.get("html_url"),
        "source": "actions",
    }


def map_status(status: dict[str, Any]) -> dict[str, Any]:
    entries = status.get("statuses") or []
    if int(status.get("total_count") or len(entries)) == 0:
        state = "no_signal"
    elif status.get("state") == "success":
        state = "success"
    elif status.get("state") == "pending":
        state = "running"
    elif status.get("state") in ("failure", "error"):
        state = "failure"
    else:
        state = "unknown"
    latest = max(entries, key=lambda entry: str(entry.get("updated_at") or ""), default={})
    return {
        "state": state,
        "workflow": latest.get("context") or "Commit status",
        "updated_at": latest.get("updated_at"),
        "url": latest.get("target_url"),
        "source": "commit-status",
    }


def collect_project(
    project: dict[str, str], cache_entries: dict[str, Any]
) -> dict[str, Any]:
    repo = project["repo"]
    repo_cache = cache_entries.setdefault(repo, {})
    encoded_repo = urllib.parse.quote(repo, safe="/")
    repo_data, repo_state = get_source(
        repo_cache, "repository", f"{API}/repos/{encoded_repo}"
    )

    if isinstance(repo_data, dict) and repo_data.get("private") is True:
        return {
            "name": project["name"],
            "repo": repo,
            "url": f"https://github.com/{repo}",
            "visibility": "private",
            "source_state": "unknown",
            "last_commit": None,
            "ci": {"state": "unknown", "source": "none"},
            "release": None,
        }

    branch = (repo_data or {}).get("default_branch")
    if not branch:
        previous = repo_cache.get("repository", {}).get("data") or {}
        branch = previous.get("default_branch")
    encoded_branch = urllib.parse.quote(str(branch or "main"), safe="")

    commit_data = None
    commit_state = "unknown"
    runs_data = None
    runs_state = "unknown"
    status_data = None
    status_state = "unknown"
    release_data = None
    release_state = "unknown"

    if branch:
        commit_data, commit_state = get_source(
            repo_cache,
            "commit",
            f"{API}/repos/{encoded_repo}/commits/{encoded_branch}?per_page=1",
        )
        runs_data, runs_state = get_source(
            repo_cache,
            "runs",
            f"{API}/repos/{encoded_repo}/actions/runs?branch={urllib.parse.quote(str(branch), safe='')}&per_page=1",
        )

    workflow_runs = (runs_data or {}).get("workflow_runs") if isinstance(runs_data, dict) else None
    if workflow_runs:
        ci = map_run(workflow_runs[0])
    else:
        status_data, status_state = get_source(
            repo_cache,
            "status",
            f"{API}/repos/{encoded_repo}/commits/{encoded_branch}/status",
        )
        ci = map_status(status_data) if isinstance(status_data, dict) else {
            "state": "unknown",
            "source": "none",
        }

    release_data, release_state = get_source(
        repo_cache, "release", f"{API}/repos/{encoded_repo}/releases/latest"
    )

    commit = None
    if isinstance(commit_data, dict):
        commit_object = commit_data.get("commit") or {}
        signature = commit_object.get("committer") or commit_object.get("author") or {}
        commit = {
            "sha": commit_data.get("sha"),
            "date": signature.get("date"),
            "message": (commit_object.get("message") or "").splitlines()[0][:120],
            "url": commit_data.get("html_url"),
        }

    release = None
    if isinstance(release_data, dict):
        release = {
            "tag": release_data.get("tag_name"),
            "name": release_data.get("name"),
            "published_at": release_data.get("published_at"),
            "url": release_data.get("html_url"),
        }

    required_states = [repo_state, commit_state, runs_state, release_state]
    if status_state != "unknown":
        required_states.append(status_state)
    if any(state == "unknown" for state in required_states):
        source_state = "cached" if any(state == "cached" for state in required_states) else "unknown"
    elif any(state == "cached" for state in required_states):
        source_state = "cached"
    else:
        source_state = "live"

    return {
        "name": project["name"],
        "repo": repo,
        "url": f"https://github.com/{repo}",
        "visibility": "public",
        "default_branch": branch or "unknown",
        "source_state": source_state,
        "last_commit": commit,
        "ci": ci,
        "release": release,
    }


def collect(root: Path = ROOT) -> dict[str, Any]:
    config = load_json(root / "profile" / "projects.json", {})
    projects = validate_config(config)
    cache_path = root / "profile" / "cache.json"
    cache = load_json(cache_path, {"schema_version": 1, "entries": {}})
    if cache.get("schema_version") != 1 or not isinstance(cache.get("entries"), dict):
        cache = {"schema_version": 1, "entries": {}}

    result_projects = []
    for index, project in enumerate(projects, start=1):
        print(f"[{index}/{len(projects)}] {project['repo']}", flush=True)
        try:
            result_projects.append(collect_project(project, cache["entries"]))
        except Exception as error:  # One damaged or renamed project must not erase the other rows.
            print(f"  degraded: {type(error).__name__}: {error}", file=sys.stderr, flush=True)
            result_projects.append({
                "name": project["name"],
                "repo": project["repo"],
                "url": f"https://github.com/{project['repo']}",
                "visibility": "unknown",
                "source_state": "unknown",
                "last_commit": None,
                "ci": {"state": "unknown", "source": "none"},
                "release": None,
            })

    snapshot = {"schema_version": 1, "owner": config["owner"], "projects": result_projects}
    atomic_json_write(cache_path, cache)
    atomic_json_write(root / "profile" / "pulse-data.json", snapshot)
    return snapshot


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT)
    args = parser.parse_args()
    snapshot = collect(args.root.resolve())
    counts: dict[str, int] = {}
    for project in snapshot["projects"]:
        state = project["ci"].get("state", "unknown")
        counts[state] = counts.get(state, 0) + 1
    print("CI evidence summary: " + ", ".join(f"{key}={value}" for key, value in sorted(counts.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
