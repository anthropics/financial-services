#!/usr/bin/env python3
"""Prepare or reuse an isolated Helixio AI environment and print one JSON result.

Uses only the standard library and runs on Python 3.9 or later. The environment itself
needs Python 3.12 or later.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

MINIMUM = (0, 3, 2)
MINIMUM_TEXT = ".".join(map(str, MINIMUM))
PACKAGE = f"helixio-ai>={MINIMUM_TEXT},<0.4"
SCHEMA = 1
SKILLS = {"helixio", "helixio-ai", "helixio-connect"}
SMOKE = "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million"
MARKER = ".helixio-plugin-environment"
OWNER = "helixio-plugin-v1\n"
PLUGIN = Path(__file__).resolve().parents[3]


class Blocked(Exception):
    def __init__(self, reason, hint):
        super().__init__(reason)
        self.reason, self.hint = reason, hint


def run(command, timeout=180):
    """Run one argument array without a shell. PYTHONPATH and PYTHONHOME must not leak in."""
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTHONHOME")}
    try:
        return subprocess.run(
            [str(part) for part in command],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            env=env,
            check=False,
        )
    except subprocess.TimeoutExpired:
        raise Blocked("A setup command timed out.", "Run setup again and allow more time.") from None
    except OSError as exc:
        raise Blocked(
            f"This host cannot run {Path(str(command[0])).name}: {exc.strerror}.",
            "Allow local process execution, or use a host that permits it.",
        ) from None


def cli(python, *args):
    """Run the Helixio CLI and return its exit code and JSON object, or None if it is not JSON."""
    result = run([python, "-I", "-m", "helixio_ai", *args])
    try:
        data = json.loads(result.stdout.decode("utf-8"))
    except ValueError:
        data = None
    return result.returncode, data if isinstance(data, dict) else None


def version_tuple(text):
    match = re.match(r"(\d+)\.(\d+)\.(\d+)", str(text))
    return tuple(int(part) for part in match.groups()) if match else (0, 0, 0)


def check(python):
    """Return the package version and skill names, or raise with what is missing."""
    upgrade = "Run setup again without --python or --package to use an isolated environment."
    _, report = cli(python, "doctor", "--json")
    if report is None or "schema_version" not in report:
        raise Blocked("Helixio AI is missing or has no doctor command.", upgrade)
    if report["schema_version"] != SCHEMA:
        raise Blocked(
            f"The doctor report uses schema {report['schema_version']}. This plugin supports {SCHEMA}.",
            "Update the Helixio plugin.",
        )
    if not report.get("ready"):
        problems = [f for f in report.get("findings", []) if f.get("blocking")]
        details = "; ".join(f"{f.get('code')} ({f.get('component')})" for f in problems)
        hints = " ".join(dict.fromkeys(str(f.get("hint", "")) for f in problems))
        raise Blocked(f"The environment is not ready: {details or 'unknown problem'}.", hints or upgrade)
    code, listing = cli(python, "skills", "list", "--json")
    if code or listing is None or listing.get("schema_version") != SCHEMA:
        raise Blocked("The skills list has no supported schema.", "Update the Helixio plugin.")
    names = {skill.get("name") for skill in listing.get("skills", [])}
    if not names >= SKILLS:
        raise Blocked(f"Missing bundled skills: {', '.join(sorted(SKILLS - names))}.", upgrade)
    version = listing.get("package_version")
    if version_tuple(version) < MINIMUM:
        raise Blocked(f"Helixio AI {version} is older than {MINIMUM_TEXT}.", upgrade)
    return version, sorted(SKILLS)


def smoke(python):
    code, result = cli(python, "ask", SMOKE)
    if (code or not result or result.get("status") != "priced"
            or result.get("synthetic") is not True
            or any(result.get(key) is None for key in ("version", "as_of", "npv_usd"))):
        raise Blocked("The synthetic smoke valuation failed.", "Run doctor and check its findings.")
    keys = ("as_of", "npv_usd", "dv01_usd_per_bp", "synthetic")
    # The result names the pricing engine, which has its own version.
    return {
        "request": SMOKE,
        "helixio_engine": result["version"],
        **{key: result[key] for key in keys if key in result},
    }


def environment_python(folder):
    return folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def python_candidates():
    names = ["python3.12", "python3.13", "python3.14", "python3", "python"]
    paths = [sys.executable, *(shutil.which(name) for name in names)]
    commands = [[path] for path in dict.fromkeys(paths) if path]
    if os.name == "nt" and shutil.which("py"):
        commands += [["py", "-3.12"], ["py", "-3.13"], ["py", "-3"]]
    return commands


def create(folder):
    """Create the environment with a local Python 3.12+, or with uv when there is none."""
    probe = "import sys, ensurepip, venv; sys.exit(sys.version_info < (3, 12))"
    for command in python_candidates():
        try:
            usable = run([*command, "-I", "-c", probe], timeout=60).returncode == 0
        except Blocked:
            continue
        if usable:
            folder.mkdir()
            if run([*command, "-I", "-m", "venv", folder], 300).returncode == 0:
                return
            raise Blocked("Python could not create the environment.", "Check venv and disk space.")
    uv = shutil.which("uv")
    if uv:
        folder.mkdir()
        if run([uv, "venv", "--seed", "--python", "3.12", folder], 600).returncode == 0:
            return
    raise Blocked(
        "No Python 3.12 or later that can create a virtual environment was found.",
        "Install Python 3.12 or later, including its venv module, then run setup again.",
    )


def pip_error(stderr):
    """Return pip's last error line without any credentials from an index URL."""
    lines = [s for s in stderr.decode("utf-8", "replace").splitlines() if s.startswith("ERROR:")]
    return re.sub(r"://[^/\s@]+@", "://", lines[-1])[:300] if lines else ""


def install(python, package):
    command = [python, "-I", "-m", "pip", "install", "--disable-pip-version-check", "--no-input"]
    result = run([*command, "--upgrade", package], timeout=900)
    if result.returncode:
        name = Path(package).name if os.path.exists(package) else package
        raise Blocked(
            f"pip could not install {name}. {pip_error(result.stderr)}".strip(),
            "Check access to PyPI or your package mirror, and that this platform has a Helixio wheel.",
        )


def default_data_dir():
    if os.name == "nt":
        base = os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local"
    else:
        base = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share"
    return Path(base) / "helixio-plugin"


def reject_link(path):
    # Python 3.9 lacks Path.is_junction(). Reject Windows reparse points too.
    try:
        info = path.lstat()
    except FileNotFoundError:
        return
    reparse = getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
    if stat.S_ISLNK(info.st_mode) or reparse:
        raise Blocked(f"Refusing linked path: {path}", "Choose an unlinked --data-dir.")


def resolve_data_dir(value):
    if value is not None and ("$" in value or not value.strip()):
        raise Blocked(
            "The plugin data directory was not filled in by this host.",
            "Run setup without --data-dir to use a per-user folder.",
        )
    folder = (Path(value) if value else default_data_dir()).expanduser()
    reject_link(folder)
    folder = folder.resolve()
    if folder == PLUGIN or PLUGIN in folder.parents:
        raise Blocked(
            "The environment must be outside the plugin folder.",
            "Choose another --data-dir. Plugin updates replace the plugin folder.",
        )
    return folder


def prepare(data_dir, package):
    """Reuse, upgrade or create the environment that this script manages."""
    folder = data_dir / "venv"
    marker = folder / MARKER
    python = environment_python(folder)
    reject_link(folder)
    existing = folder.exists()
    if existing:
        if not folder.is_dir():
            raise Blocked(f"{folder} is not a directory.", "Choose another --data-dir.")
        # The executable itself is normally a symlink on Unix.
        for path in (marker, folder / "pyvenv.cfg", python.parent):
            reject_link(path)
        if not marker.is_file() or marker.read_bytes() != OWNER.encode():
            raise Blocked(
                f"Cannot verify ownership of {folder}.",
                "Choose a fresh --data-dir or check the existing interpreter with --python.",
            )
    if existing and python.exists() and (folder / "pyvenv.cfg").is_file():
        try:
            return python, *check(python), "reused"
        except Blocked:
            try:
                has_pip = run([python, "-I", "-m", "pip", "--version"]).returncode == 0
            except Blocked:
                has_pip = False
            if has_pip:
                install(python, package)
                return python, *check(python), "upgraded"
    data_dir.mkdir(parents=True, exist_ok=True)
    # Never clear a directory. Keep a broken managed environment for recovery.
    if existing:
        backup = Path(tempfile.mkdtemp(prefix="helixio-backup-", dir=data_dir))
        folder.rename(backup / "venv")
    create(folder)
    with marker.open("xb") as handle:
        handle.write(OWNER.encode())
    install(python, package)
    return python, *check(python), "created"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    place = parser.add_mutually_exclusive_group()
    place.add_argument("--data-dir", help="Folder for the environment. Default: a per-user folder")
    place.add_argument("--python", help="Check an existing interpreter without changing it")
    parser.add_argument("--package", default=PACKAGE, help="Requirement or wheel path to install")
    args = parser.parse_args(argv)
    try:
        if args.python:
            # Keep the path as given. Resolving a virtual environment's link would leave it.
            python = Path(os.path.abspath(os.path.expanduser(args.python)))
            version, skills = check(python)
            action = "checked"
        else:
            python, version, skills, action = prepare(resolve_data_dir(args.data_dir), args.package)
        result = {
            "status": "ready",
            "python": str(python),
            "action": action,
            "helixio_ai": version,
            "skills": skills,
            "smoke": smoke(python),
        }
    except OSError as exc:
        result = {"status": "blocked", "reason": str(exc), "hint": "Check --data-dir permissions."}
    except Blocked as exc:
        result = {"status": "blocked", "reason": exc.reason, "hint": exc.hint}
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "ready" else 1


if __name__ == "__main__":
    sys.exit(main())
