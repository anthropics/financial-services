"""Regression tests for two coverage gaps in scripts/check.py.

check.py is a top-level script, so each test copies it into a minimal
synthetic tree and runs it there as a subprocess.
"""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

pytest.importorskip("yaml")

CHECK_PY = Path(__file__).resolve().parents[1] / "scripts" / "check.py"


def make_tree(tmp_path: Path) -> Path:
    (tmp_path / "scripts").mkdir()
    shutil.copy(CHECK_PY, tmp_path / "scripts" / "check.py")
    (tmp_path / ".claude-plugin").mkdir()
    (tmp_path / ".claude-plugin" / "marketplace.json").write_text('{"plugins": []}')
    (tmp_path / "managed-agent-cookbooks").mkdir()
    return tmp_path


def run_check(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(root / "scripts" / "check.py")],
        capture_output=True,
        text=True,
    )


def add_install_plugin(root: Path, plugin_json: str) -> Path:
    plugin_dir = root / "claude-for-msft-365-install" / ".claude-plugin"
    plugin_dir.mkdir(parents=True)
    manifest = plugin_dir / "plugin.json"
    manifest.write_text(plugin_json)
    return manifest


def test_top_level_plugin_json_is_parsed(tmp_path):
    root = make_tree(tmp_path)
    add_install_plugin(root, "{not json")
    result = run_check(root)
    assert result.returncode == 1
    assert "claude-for-msft-365-install/.claude-plugin/plugin.json" in result.stderr


def test_psm1_and_psd1_must_be_ascii(tmp_path):
    root = make_tree(tmp_path)
    add_install_plugin(root, '{"name": "claude-for-msft-365-install"}')
    scripts = root / "claude-for-msft-365-install" / "scripts"
    scripts.mkdir(parents=True)
    (scripts / "module.psm1").write_bytes("# caf\u00e9\n".encode("utf-8"))
    (scripts / "data.psd1").write_bytes("# caf\u00e9\n".encode("utf-8"))
    result = run_check(root)
    assert result.returncode == 1
    assert "module.psm1" in result.stderr
    assert "data.psd1" in result.stderr


def test_clean_tree_and_bom_file_pass(tmp_path):
    root = make_tree(tmp_path)
    add_install_plugin(root, '{"name": "claude-for-msft-365-install"}')
    scripts = root / "claude-for-msft-365-install" / "scripts"
    scripts.mkdir(parents=True)
    (scripts / "module.psm1").write_bytes(b"# plain ascii\n")
    # A UTF-8 BOM tells PowerShell 5.1 the encoding, so non-ASCII is fine.
    (scripts / "data.psd1").write_bytes(b"\xef\xbb\xbf# caf\xc3\xa9\n")
    result = run_check(root)
    assert result.returncode == 0, result.stderr
