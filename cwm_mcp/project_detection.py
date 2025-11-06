from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from typing import Iterable, List, Dict, Any, Tuple

from .types import Project, ProjectType

DEFAULT_EXCLUDES = {".git", "node_modules", ".venv", "venv", "dist", "build", ".mypy_cache", ".pytest_cache", "target", "bin", "obj", ".idea", ".vscode"}


def load_config_roots(config_path: Path) -> list[Path]:
    if config_path.exists():
        try:
            data = json.loads(config_path.read_text(encoding="utf-8"))
            roots = data.get("roots", [])
            return [Path(r).expanduser().resolve() for r in roots if r]
        except Exception:
            return []
    return []


def env_roots() -> list[Path]:
    # Accept semicolon (Windows) or colon (POSIX) separated list
    val = os.getenv("CWM_PROJECT_ROOTS")
    if not val:
        return []
    sep = ";" if ";" in val else ":"
    return [Path(p).expanduser().resolve() for p in val.split(sep) if p]


def default_roots() -> list[Path]:
    candidates = [
        Path.cwd(),
        Path.home() / "source" / "repos",
        Path.home() / "Projects",
        Path.home() / "src",
    ]
    uniq: list[Path] = []
    seen = set()
    for p in candidates:
        try:
            rp = p.resolve()
            if rp.exists() and rp not in seen:
                uniq.append(rp)
                seen.add(rp)
        except Exception:
            pass
    return uniq


def compute_id(p: Path) -> str:
    return hashlib.sha1(str(p).encode("utf-8")).hexdigest()[:12]


def detect_type(path: Path) -> Tuple[ProjectType, Dict[str, Any]]:
    # Returns (type, extra)
    files = {f.name for f in path.iterdir() if f.is_file()}
    # Node
    if "package.json" in files:
        pkg_mgr = "npm"
        if (path / "pnpm-lock.yaml").exists():
            pkg_mgr = "pnpm"
        elif (path / "yarn.lock").exists():
            pkg_mgr = "yarn"
        extra = {"packageManager": pkg_mgr}
        return "node", extra
    # Python
    if "pyproject.toml" in files or "setup.py" in files or "setup.cfg" in files:
        extra: Dict[str, Any] = {}
        if (path / "poetry.lock").exists():
            extra["pythonManager"] = "poetry"
        return "python", extra
    # .NET
    if any(path.glob("*.sln")) or any(path.glob("*.csproj")) or any(path.glob("*.fsproj")):
        return ".net", {}
    # Java Maven
    if "pom.xml" in files:
        return "java-maven", {}
    # Java Gradle
    if "build.gradle" in files or "build.gradle.kts" in files or (path / "gradlew").exists() or (path / "gradlew.bat").exists():
        return "java-gradle", {"hasWrapper": (path / "gradlew").exists() or (path / "gradlew.bat").exists()}
    # Rust
    if "Cargo.toml" in files:
        return "rust", {}
    # Go
    if "go.mod" in files:
        return "go", {}
    # Ruby
    if "Gemfile" in files:
        return "ruby", {"hasRake": (path / "Rakefile").exists()}
    # PHP
    if "composer.json" in files:
        return "php", {}
    return "unknown", {}


def is_project_dir(path: Path) -> bool:
    t, _ = detect_type(path)
    return t != "unknown"


def iter_projects(roots: Iterable[Path], max_depth: int = 4) -> List[Project]:
    projects: list[Project] = []
    seen_paths: set[Path] = set()

    def walk(base: Path, depth: int) -> None:
        if depth < 0:
            return
        try:
            for entry in base.iterdir():
                if entry.name in DEFAULT_EXCLUDES:
                    continue
                if entry.is_dir():
                    if is_project_dir(entry):
                        ptype, extra = detect_type(entry)
                        proj = Project(
                            id=compute_id(entry),
                            name=entry.name,
                            path=str(entry.resolve()),
                            type=ptype,
                            build_supported=ptype != "unknown",
                            test_supported=ptype != "unknown",
                            extra=extra,
                        )
                        if entry not in seen_paths:
                            projects.append(proj)
                            seen_paths.add(entry)
                        # Do not descend into project directory to avoid nested detection noise
                        continue
                    # descend
                    walk(entry, depth - 1)
        except PermissionError:
            return

    for r in roots:
        if r.exists() and r.is_dir():
            walk(r, max_depth)

    return projects


def get_roots(config_path: Path | None = None) -> list[Path]:
    roots = env_roots()
    if not roots:
        cfg = load_config_roots(config_path or (Path.cwd() / "cwm.config.json"))
        roots = cfg or default_roots()
    return roots
