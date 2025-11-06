from __future__ import annotations

import os
import platform
import shlex
import subprocess
from dataclasses import asdict
from pathlib import Path
from typing import List, Tuple, Dict, Any

from .types import CommandResult


def _run(cmd: List[str], cwd: Path) -> CommandResult:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            shell=False,
        )
        return CommandResult(
            ok=proc.returncode == 0,
            exit_code=proc.returncode,
            command=cmd,
            cwd=str(cwd),
            stdout=proc.stdout,
            stderr=proc.stderr,
        )
    except FileNotFoundError as e:
        return CommandResult(
            ok=False,
            exit_code=127,
            command=cmd,
            cwd=str(cwd),
            stdout="",
            stderr=str(e),
        )


def _has(path: Path, name: str) -> bool:
    return (path / name).exists()


def _pkg_manager_for_node(path: Path) -> str:
    if _has(path, "pnpm-lock.yaml"):
        return "pnpm"
    if _has(path, "yarn.lock"):
        return "yarn"
    return "npm"


def build_command(project_type: str, path: Path) -> List[str] | None:
    if project_type == "node":
        pm = _pkg_manager_for_node(path)
        if pm == "pnpm":
            return ["pnpm", "build"]
        if pm == "yarn":
            return ["yarn", "build"]
        return ["npm", "run", "build"]
    if project_type == "python":
        # Prefer poetry if present
        if _has(path, "poetry.lock"):
            return ["poetry", "build"]
        # Fallback to PEP 517 build
        return [
            os.environ.get("PYTHON", "python"),
            "-m",
            "build",
        ]
    if project_type == ".net":
        return ["dotnet", "build"]
    if project_type == "java-maven":
        return ["mvn", "-q", "-DskipTests", "package"]
    if project_type == "java-gradle":
        if platform.system() == "Windows":
            if _has(path, "gradlew.bat"):
                return ["cmd", "/c", "gradlew.bat", "build", "-x", "test"]
            return ["gradle", "build", "-x", "test"]
        else:
            if _has(path, "gradlew"):
                return ["bash", "-lc", "./gradlew build -x test"]
            return ["gradle", "build", "-x", "test"]
    if project_type == "rust":
        return ["cargo", "build", "--release"]
    if project_type == "go":
        return ["go", "build", "./..."]
    if project_type == "ruby":
        if _has(path, "Rakefile"):
            return ["bundle", "exec", "rake", "build"]
        return ["ruby", "-e", "puts 'No standard build for Ruby' && exit 0"]
    if project_type == "php":
        return ["composer", "run", "build"]
    return None


def test_command(project_type: str, path: Path) -> List[str] | None:
    if project_type == "node":
        pm = _pkg_manager_for_node(path)
        if pm == "pnpm":
            return ["pnpm", "test"]
        if pm == "yarn":
            return ["yarn", "test"]
        return ["npm", "test"]
    if project_type == "python":
        if _has(path, "poetry.lock"):
            return ["poetry", "run", "pytest"]
        # Prefer pytest, fallback to unittest
        return [os.environ.get("PYTHON", "python"), "-m", "pytest"]
    if project_type == ".net":
        return ["dotnet", "test"]
    if project_type == "java-maven":
        return ["mvn", "-q", "test"]
    if project_type == "java-gradle":
        if platform.system() == "Windows":
            if _has(path, "gradlew.bat"):
                return ["cmd", "/c", "gradlew.bat", "test"]
            return ["gradle", "test"]
        else:
            if _has(path, "gradlew"):
                return ["bash", "-lc", "./gradlew test"]
            return ["gradle", "test"]
    if project_type == "rust":
        return ["cargo", "test"]
    if project_type == "go":
        return ["go", "test", "./..."]
    if project_type == "ruby":
        if _has(path, "Rakefile"):
            return ["bundle", "exec", "rake", "test"]
        return ["ruby", "-e", "puts 'No standard tests for Ruby' && exit 0"]
    if project_type == "php":
        return ["composer", "run", "test"]
    return None


def run_build(project_type: str, path: Path) -> CommandResult:
    cmd = build_command(project_type, path)
    if not cmd:
        return CommandResult(False, 127, ["<none>"], str(path), "", f"No build command for type {project_type}")
    return _run(cmd, path)


def run_tests(project_type: str, path: Path) -> CommandResult:
    cmd = test_command(project_type, path)
    if not cmd:
        return CommandResult(False, 127, ["<none>"], str(path), "", f"No test command for type {project_type}")
    return _run(cmd, path)
