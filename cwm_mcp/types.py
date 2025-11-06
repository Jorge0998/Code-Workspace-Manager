from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Literal, Optional, Dict, Any

ProjectType = Literal[
    "node",
    "python",
    ".net",
    "java-maven",
    "java-gradle",
    "rust",
    "go",
    "ruby",
    "php",
    "unknown",
]


@dataclass
class Project:
    id: str
    name: str
    path: str
    type: ProjectType
    build_supported: bool
    test_supported: bool
    extra: Dict[str, Any]

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


@dataclass
class CommandResult:
    ok: bool
    exit_code: int
    command: list[str]
    cwd: str
    stdout: str
    stderr: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
