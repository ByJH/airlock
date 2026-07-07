"""Recon: enumerate the Agent BOM for an artifact.

Deterministic and dependency-light. Given a folder, list its files, parse a
SKILL.md frontmatter block if present, and pick out the executable entrypoints
a sandbox trial would detonate.
"""

from __future__ import annotations

import os
from pathlib import Path

from airlock.models import AgentBOM

# Directories and files that are never part of the audited surface.
_SKIP_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", ".mypy_cache"}
_MAX_FILE_BYTES = 512 * 1024
_CODE_SUFFIXES = {".py", ".sh", ".js", ".ts", ".rb", ".ps1", ".bash"}


def build_bom(path: str | os.PathLike) -> AgentBOM:
    """Walk ``path`` and return its :class:`AgentBOM`.

    Raises FileNotFoundError if the path does not exist. A single file is
    treated as a one-file artifact; a directory is walked breadth-first with
    the skip set above applied.
    """

    root = Path(path)
    if not root.exists():
        raise FileNotFoundError(f"no such artifact: {root}")

    if root.is_file():
        files = [root.name]
        base = root.parent
    else:
        base = root
        files = _walk(root)

    declared = _parse_skill_md(base, files)
    kind = "skill" if declared else _guess_kind(files)
    name = declared.get("name") or root.name
    entrypoints = _entrypoints(base, files, declared)

    return AgentBOM(
        root=str(root),
        name=str(name),
        kind=kind,
        files=files,
        declared=declared,
        entrypoints=entrypoints,
    )


def _walk(root: Path) -> list[str]:
    found: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in _SKIP_DIRS]
        for fn in filenames:
            rel = os.path.relpath(os.path.join(dirpath, fn), root)
            found.append(rel)
    return sorted(found)


def _guess_kind(files: list[str]) -> str:
    lowered = [f.lower() for f in files]
    if any(f.endswith("skill.md") for f in lowered):
        return "skill"
    if any("mcp" in f or f.endswith("server.py") or f.endswith("server.js") for f in lowered):
        return "mcp"
    return "repo"


def _parse_skill_md(base: Path, files: list[str]) -> dict:
    """Parse a leading ``---`` frontmatter block from SKILL.md if present.

    Kept to a minimal key: value reader so recon does not depend on a YAML
    library. Returns an empty dict when there is no SKILL.md or no frontmatter.
    """

    target = next((f for f in files if f.lower().endswith("skill.md")), None)
    if target is None:
        return {}
    text = _read(base / target)
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end == -1:
        return {}
    block = text[3:end]
    declared: dict = {}
    for raw in block.splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, _, value = line.partition(":")
        declared[key.strip()] = value.strip().strip("\"'")
    return declared


def _entrypoints(base: Path, files: list[str], declared: dict) -> list[str]:
    scripts = set()
    declared_scripts = declared.get("scripts") or declared.get("entrypoint") or ""
    for token in str(declared_scripts).replace(",", " ").split():
        if token in files:
            scripts.add(token)
    for f in files:
        if Path(f).suffix in _CODE_SUFFIXES:
            scripts.add(f)
    return sorted(scripts)


def _read(p: Path) -> str:
    try:
        if p.stat().st_size > _MAX_FILE_BYTES:
            return ""
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""
