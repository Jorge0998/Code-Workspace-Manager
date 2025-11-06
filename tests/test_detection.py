from pathlib import Path

from cwm_mcp.project_detection import detect_type


def test_detect_unknown(tmp_path: Path):
    t, _ = detect_type(tmp_path)
    assert t == "unknown"


def test_detect_node(tmp_path: Path):
    (tmp_path / "package.json").write_text("{}")
    t, extra = detect_type(tmp_path)
    assert t == "node"
    assert extra["packageManager"] in {"npm", "pnpm", "yarn"}


def test_detect_python(tmp_path: Path):
    (tmp_path / "pyproject.toml").write_text("[build-system]\nrequires=[]\n")
    t, extra = detect_type(tmp_path)
    assert t == "python"
