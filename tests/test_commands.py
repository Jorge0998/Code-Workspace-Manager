from pathlib import Path

from cwm_mcp.commands import build_command, test_command


def test_node_commands(tmp_path: Path):
    (tmp_path / "package.json").write_text("{}")
    assert build_command("node", tmp_path)
    assert test_command("node", tmp_path)


def test_python_commands(tmp_path: Path):
    (tmp_path / "pyproject.toml").write_text("[build-system]\nrequires=[]\n")
    assert build_command("python", tmp_path)
    assert test_command("python", tmp_path)
