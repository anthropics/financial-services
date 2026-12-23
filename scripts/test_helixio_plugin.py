#!/usr/bin/env python3
"""Test the Helixio partner plugin with synthetic data only.

    python3 scripts/test_helixio_plugin.py

The fixture tests need no packages. To run the engine tests too, set HELIXIO_AI_PACKAGE to a
requirement or wheel path for helixio-ai 0.3.2 or later. They install it into temporary folders.
No test opens a Bloomberg session or contacts a market data service.
"""
import contextlib
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "plugins/partner-built/helixio"
SKILL = PLUGIN / "skills/helixio-integration"
PACKAGE = os.environ.get("HELIXIO_AI_PACKAGE")
COMMANDS = {"setup", "price", "curve", "risk", "bloomberg"}
SWAP = "Receive fixed 4% on a 5Y USD SOFR swap for USD 10 million"
BOND = "4.5% USD fixed bond issued 2025-05-15 due 2035-05-15 face USD 1m"
FORWARD = "Buy EUR 1m forward at 1.11 USD per EUR on 2027-03-25"


def load(name):
    spec = importlib.util.spec_from_file_location(name, SKILL / f"scripts/{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


setup, verify_report = load("setup"), load("verify_report")


def call(main, *args):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        code = main([str(a) for a in args])
    return code, json.loads(output.getvalue())


class Temporary(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.tmp = Path(folder.name).resolve()


class Packaging(unittest.TestCase):
    def test_marketplace_entry(self):
        plugins = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text())["plugins"]
        entry = next(p for p in plugins if p["name"] == "helixio")
        self.assertEqual((ROOT / entry["source"]).resolve(), PLUGIN)
        manifest = json.loads((PLUGIN / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(manifest["name"], "helixio")
        self.assertFalse(manifest.get("dependencies"))

    def test_commands_use_the_one_skill(self):
        self.assertEqual([p.name for p in (PLUGIN / "skills").iterdir()], [SKILL.name])
        self.assertEqual({p.stem for p in (PLUGIN / "commands").glob("*.md")}, COMMANDS)
        skill = (SKILL / "SKILL.md").read_text()
        for path in (PLUGIN / "commands").glob("*.md"):
            text = path.read_text()
            self.assertIn(f"**{SKILL.name}** skill", text)
            self.assertIn("$ARGUMENTS", text)
        for section in ("Environment", "Price", "Curve and risk", "Connected market data",
                        "Persistent skills"):
            self.assertIn(f"\n## {section}\n", skill)

    def test_local_links_and_scripts_resolve(self):
        for path in PLUGIN.rglob("*.md"):
            text = path.read_text()
            for link in re.findall(r"\]\(([^)#]+)", text):
                if "://" not in link:
                    self.assertTrue((path.parent / link).resolve().is_file(), f"{path}: {link}")
            for script in re.findall(r"\$\{CLAUDE_PLUGIN_ROOT\}/([\w./-]+)", text):
                self.assertTrue((PLUGIN / script).is_file(), script)

    def test_no_bare_helixio_commands(self):
        text = (SKILL / "SKILL.md").read_text()
        for block in re.findall(r"```sh\n(.*?)```", text, re.DOTALL):
            for line in filter(None, map(str.strip, block.splitlines())):
                self.assertRegex(line, r'^(PYTHON -I -m helixio_ai |(?:PYTHON|python3) "\$\{CLAUDE_PLUGIN_ROOT\})')


class Host:
    """Stand in for local processes and record every command."""

    def __init__(self, folder, **state):
        self.folder, self.commands = folder, []
        self.schema, self.version, self.ready = 1, setup.MINIMUM_TEXT, True
        self.pip, self.after = 0, {}
        vars(self).update(state)

    def __call__(self, command, timeout=0):
        command = [str(c) for c in command]
        self.commands.append(command)
        reply = lambda code, data=None: subprocess.CompletedProcess(
            command, code, json.dumps(data).encode() if data is not None else b"not json", b"")
        if "venv" in command:
            python = setup.environment_python(Path(command[-1]))
            python.parent.mkdir(parents=True)
            python.touch()
            (Path(command[-1]) / "pyvenv.cfg").touch()
            return reply(0)
        if "install" in command:
            vars(self).update(self.after)
            return reply(self.pip)
        if "doctor" in command:
            if self.schema is None:
                return reply(2)
            blocking = {"code": "import_failed", "component": "helixio", "blocking": True,
                        "hint": "Reinstall."}
            return reply(0 if self.ready else 1, {"schema_version": self.schema,
                         "ready": self.ready, "findings": [] if self.ready else [blocking]})
        if "list" in command:
            return reply(0, {"schema_version": self.schema, "package_version": self.version,
                             "skills": [{"name": n} for n in setup.SKILLS]})
        if "ask" in command:
            return reply(0, {"status": "priced", "synthetic": True, "as_of": "2026-09-25",
                             "version": "0.2.0", "npv_usd": -1.0, "dv01_usd_per_bp": -1.0})
        return reply(0)

    def count(self, word):
        return sum(word in c for c in self.commands)


class SetupFixtures(Temporary):
    def go(self, host, *args):
        with mock.patch.object(setup, "run", host):
            return call(setup.main, *args)

    def test_clean_then_repeated_then_plugin_update(self):
        data = self.tmp / "data dir"
        host = Host(data)
        code, first = self.go(host, "--data-dir", data)
        self.assertEqual((code, first["status"], first["action"]), (0, "ready", "created"))
        self.assertEqual(first["python"], str(setup.environment_python(data / "venv")))
        self.assertEqual(host.count("install"), 1)
        self.assertIn(setup.PACKAGE, next(c for c in host.commands if "install" in c))
        again = Host(data)
        # A plugin update changes the plugin folder and keeps the data folder.
        with mock.patch.object(setup, "PLUGIN", self.tmp / "plugin-0.2.0"):
            code, second = self.go(again, "--data-dir", data)
        self.assertEqual((code, second["action"], second["python"]), (0, "reused", first["python"]))
        self.assertEqual((again.count("install"), again.count("venv")), (0, 0))
        self.assertEqual(again.count("doctor"), 1)

    def test_smoke_accepts_price_only(self):
        price = dict(status="priced", synthetic=True, as_of="2026-09-25", version="x", npv_usd=0)
        with mock.patch.object(setup, "cli", return_value=(0, price)):
            result = setup.smoke("python")
        self.assertEqual(result["npv_usd"], 0)
        self.assertNotIn("dv01_usd_per_bp", result)

    def test_stale_parent_marker_cannot_authorize_a_replacement(self):
        (self.tmp / setup.MARKER).touch()
        folder = self.tmp / "venv"
        folder.mkdir()
        (folder / "keep").write_text("mine")
        for invalid in (None, "unknown"):
            if invalid:
                (folder / setup.MARKER).write_text(invalid)
            host = Host(self.tmp)
            self.assertEqual(self.go(host, "--data-dir", self.tmp)[0], 1)
            self.assertEqual(host.commands, [])
            self.assertEqual((folder / "keep").read_text(), "mine")

    def test_broken_owned_directory_is_preserved(self):
        self.go(Host(self.tmp), "--data-dir", self.tmp)
        folder = self.tmp / "venv"
        setup.environment_python(folder).unlink()
        (folder / "keep").write_text("mine")
        host = Host(self.tmp)
        code, result = self.go(host, "--data-dir", self.tmp)
        self.assertEqual((code, result["status"]), (0, "ready"))
        self.assertEqual(host.count("--clear"), 0)
        self.assertEqual(next(self.tmp.glob("helixio-backup-*/venv/keep")).read_text(), "mine")

    def test_linked_environment_and_marker_are_refused(self):
        folder = self.tmp / "venv"
        target = self.tmp / "other"
        target.mkdir()
        (target / setup.MARKER).write_bytes(setup.OWNER.encode())
        try:
            folder.symlink_to(target, target_is_directory=True)
        except OSError as exc:
            self.skipTest(str(exc))
        host = Host(self.tmp)
        self.assertEqual(self.go(host, "--data-dir", self.tmp)[0], 1)
        folder.unlink()
        folder.mkdir()
        (folder / setup.MARKER).symlink_to(target / setup.MARKER)
        self.assertEqual(self.go(host, "--data-dir", self.tmp)[0], 1)
        self.assertEqual(host.commands, [])

    def test_old_environment_is_upgraded_in_isolation(self):
        self.go(Host(self.tmp), "--data-dir", self.tmp)
        host = Host(self.tmp, schema=None, after={"schema": 1})
        code, result = self.go(host, "--data-dir", self.tmp)
        self.assertEqual((code, result["action"]), (0, "upgraded"))

    def test_upgrade_to_bundled_bond_and_risk_defaults(self):
        self.go(Host(self.tmp), "--data-dir", self.tmp)
        host = Host(self.tmp, version="0.3.1", after={"version": "0.3.2"})
        code, result = self.go(host, "--data-dir", self.tmp)
        self.assertEqual((code, result["action"], result["helixio_ai"]), (0, "upgraded", "0.3.2"))
        self.assertIn("helixio-ai>=0.3.2,<0.4", next(c for c in host.commands if "install" in c))
        personal = Host(self.tmp, version="0.3.1")
        code, result = self.go(personal, "--python", self.tmp / "personal/bin/python")
        self.assertEqual((code, personal.count("install")), (1, 0))
        self.assertIn("older than 0.3.2", result["reason"])

    def test_blocked_states(self):
        self.go(Host(self.tmp), "--data-dir", self.tmp)
        for state, text in [({"schema": 2}, "schema 2"), ({"ready": False}, "import_failed"),
                            ({"version": "0.2.9"}, "older"), ({"schema": None}, "no doctor")]:
            with self.subTest(state):
                host = Host(self.tmp, **state)
                code, result = self.go(host, "--data-dir", self.tmp)
                self.assertEqual((code, result["status"]), (1, "blocked"))
                self.assertIn(text, result["reason"])
                self.assertTrue(result["hint"])
                self.assertEqual(host.count("ask"), 0)

    def test_failed_install_is_blocked(self):
        code, result = self.go(Host(self.tmp, pip=1), "--data-dir", self.tmp)
        self.assertEqual((code, result["status"]), (1, "blocked"))
        self.assertIn("pip could not install", result["reason"])

    def test_pip_error_is_shown_without_credentials(self):
        stderr = b"WARNING: retry\nERROR: No match at https://user:s3cret@mirror.example/simple\n"
        shown = setup.pip_error(stderr)
        self.assertEqual(shown, "ERROR: No match at https://mirror.example/simple")
        self.assertEqual(setup.pip_error(b""), "")

    def test_execution_not_permitted(self):
        with mock.patch.object(setup.subprocess, "run", side_effect=PermissionError(1, "denied")):
            code, result = call(setup.main, "--data-dir", self.tmp)
            self.assertEqual((code, result["status"]), (1, "blocked"))
            code, result = call(setup.main, "--python", sys.executable)
        self.assertEqual((code, result["status"]), (1, "blocked"))
        self.assertIn("cannot run", result["reason"])

    def test_no_suitable_python(self):
        with mock.patch.object(setup, "python_candidates", return_value=[]), \
                mock.patch.object(setup.shutil, "which", return_value=None):
            code, result = call(setup.main, "--data-dir", self.tmp)
        self.assertEqual(code, 1)
        self.assertIn("Python 3.12", result["reason"])

    def test_user_interpreter_is_never_changed(self):
        host = Host(self.tmp, version="0.2.0")
        code, result = self.go(host, "--python", self.tmp / "mine/bin/python")
        self.assertEqual((code, result["status"]), (1, "blocked"))
        self.assertEqual((host.count("install"), host.count("venv")), (0, 0))
        code, result = self.go(Host(self.tmp), "--python", self.tmp / "mine/bin/python")
        self.assertEqual((code, result["action"]), (0, "checked"))

    def test_refused_locations(self):
        (self.tmp / "venv").mkdir()
        (self.tmp / "venv/keep.txt").write_text("mine")
        for value in (self.tmp, "${CLAUDE_PLUGIN_DATA}", "", PLUGIN / "data"):
            with self.subTest(value):
                host = Host(self.tmp)
                code, result = self.go(host, "--data-dir", value)
                self.assertEqual((code, result["status"]), (1, "blocked"))
                self.assertEqual(host.commands, [])
        self.assertEqual((self.tmp / "venv/keep.txt").read_text(), "mine")
        self.assertFalse((PLUGIN / "data").exists())

    def test_default_folder_is_outside_the_plugin(self):
        with mock.patch.dict(os.environ, {"XDG_DATA_HOME": str(self.tmp),
                                          "LOCALAPPDATA": str(self.tmp)}):
            self.assertEqual(setup.resolve_data_dir(None), self.tmp / "helixio-plugin")


class ReportFixtures(unittest.TestCase):
    def test_price_only_reports_need_no_risk_or_bond_breakdown(self):
        base = dict(status="priced", as_of="2026-09-25", version="x",
                    market={"synthetic": True}, npv_usd=15.0)
        for trade in ({"tenor": "5Y"}, {"coupon_percent": 4.5, "face_usd": 100}):
            self.assertEqual(verify_report.verify(dict(base, trade=trade)), [])
        book = dict(base, trade={"positions": [{"tenor": "5Y"}]},
                    positions=[{"id": "1", "npv_usd": 15.0}])
        self.assertEqual(verify_report.verify(book, ["swap"]), [])

    def risk(self):
        def item(key, npv, dv01, buckets):
            return {"id": key, "npv_usd": npv, "dv01_usd_per_bp": dv01,
                    "par_dv01_usd_per_bp": sum(buckets), "sofr_buckets_usd_per_bp":
                    dict(zip(("1Y", "5Y"), buckets))}
        return {"status": "priced", "as_of": "2026-09-25", "version": "x", "market": {"q": 1},
                "trade": {"positions": [{"tenor": "5Y"}, {"coupon_percent": 4.5}]},
                "positions": [item("1", 10.0, 1.0, (0.5, 0.75)), item("2", 5.0, 2.0, (1.0, 1.25))],
                "npv_usd": 15.0, "dv01_usd_per_bp": 3.0, "par_dv01_usd_per_bp": 3.5,
                "sofr_buckets_usd_per_bp": {"1Y": 1.5, "5Y": 2.0}}

    def test_consistent(self):
        self.assertEqual(verify_report.verify(self.risk(), ["swap", "bond"]), [])

    def test_inconsistent_reports_are_flagged(self):
        def edit(path, value):
            report = self.risk()
            target = report
            for key in path[:-1]:
                target = target[key]
            target[path[-1]] = value
            return report
        cases = [
            (edit(["npv_usd"], 15.01), "npv_usd total"),
            (edit(["positions", 1, "dv01_usd_per_bp"], 2.5), "dv01_usd_per_bp total"),
            (edit(["sofr_buckets_usd_per_bp", "5Y"], 2.1), "book SOFR buckets"),
            (edit(["positions", 0, "sofr_buckets_usd_per_bp", "1Y"], 9.0), "position 1 SOFR"),
            (edit(["positions", 0, "id"], "2"), "position ids"),
            (edit(["npv_usd"], None), "npv_usd is missing"),
            (edit(["npv_usd"], float("nan")), "npv_usd is missing"),
            (edit(["as_of"], None), "as_of is missing"),
            (edit(["status"], "needs_input"), "no result"),
        ]
        for report, text in cases:
            with self.subTest(text):
                self.assertIn(text, " ".join(verify_report.verify(report)))
        self.assertIn("expected ['bond', 'swap']",
                      " ".join(verify_report.verify(self.risk(), ["bond", "swap"])))


@unittest.skipUnless(PACKAGE, "set HELIXIO_AI_PACKAGE to run the engine tests")
class Engine(Temporary):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.data = Path(folder.name).resolve() / "plugin data"
        cls.home = cls.data.parent / "home"
        cls.home.mkdir()
        cls.first = cls.run_setup("--data-dir", cls.data, "--package", PACKAGE)
        cls.python = cls.first["python"]

    @classmethod
    def process(cls, *command, **extra):
        env = {**os.environ, "HOME": str(cls.home), "USERPROFILE": str(cls.home), **extra}
        return subprocess.run([str(c) for c in command], cwd=cls.home, env=env, text=True,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8")

    @classmethod
    def run_setup(cls, *args, script=SKILL / "scripts/setup.py", **extra):
        result = cls.process(sys.executable, script, *args, **extra)
        data = json.loads(result.stdout)
        assert data["status"] == "ready", data
        return data

    def cli(self, *args):
        return self.process(self.python, "-I", "-m", "helixio_ai", *args)

    def ask(self, text):
        return json.loads(self.cli("ask", text).stdout)

    def engine(self, code):
        result = self.process(self.python, "-I", "-c", code)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def verified(self, result, *args):
        path = self.tmp / "result.json"
        path.write_text(json.dumps(result))
        return call(verify_report.main, path, *args)

    # Setup and skill loading

    def test_setup_reuses_after_a_plugin_update(self):
        self.assertEqual(self.first["action"], "created")
        for folder in (".claude", ".agents"):
            self.assertFalse((self.home / folder).exists())
        updated = self.tmp / "helixio-9.9.9"
        shutil.copytree(PLUGIN, updated)
        script = updated / "skills/helixio-integration/scripts/setup.py"
        second = self.run_setup("--data-dir", self.data, "--package", "/not/used", script=script)
        self.assertEqual((second["action"], second["python"]), ("reused", self.python))

    def test_selected_interpreter_ignores_path(self):
        fake = self.tmp / "bin"
        fake.mkdir()
        for name in ("python", "python3", "helixio-ai", "pip"):
            (fake / name).write_text(f"#!/bin/sh\ntouch '{self.tmp}/wrong'\nexit 9\n")
            (fake / name).chmod(0o755)
        path = f"{fake}{os.pathsep}{os.environ['PATH']}"
        second = self.run_setup("--data-dir", self.data, PATH=path)
        self.assertEqual(second["python"], self.python)
        for args in (["ask", SWAP], ["doctor", "--json"], ["skills", "list", "--json"]):
            result = self.process(self.python, "-I", "-m", "helixio_ai", *args, PATH=path)
            self.assertEqual(result.returncode, 0)
        self.assertFalse((self.tmp / "wrong").exists())

    def test_read_and_export_skills(self):
        listing = json.loads(self.cli("skills", "list", "--json").stdout)
        names = [skill["name"] for skill in listing["skills"]]
        self.assertEqual(set(names), setup.SKILLS)
        target = self.tmp / "skills"
        self.assertEqual(self.cli("skills", "export", "--directory", target).returncode, 0)
        checked = 0
        for name in names:
            entry = (target / name / "SKILL.md").read_text(encoding="utf-8")
            self.assertEqual(self.cli("skills", "show", name).stdout, entry)
            for path in (target / name).rglob("*.md"):
                for link in re.findall(r"\]\(([^)#]+)", path.read_text(encoding="utf-8")):
                    if "://" not in link:
                        self.assertTrue((path.parent / link).is_file(), f"{path}: {link}")
                        checked += 1
        self.assertGreater(checked, 50)

    def test_persistent_skills_survive_plugin_removal(self):
        plugin_data, own = self.tmp / "plugin-data", self.tmp / "own"
        plugin_data.mkdir()
        chosen = self.run_setup("--data-dir", own, "--package", PACKAGE)["python"]
        home = self.tmp / "home"
        mine = home / ".claude/skills/helixio/SKILL.md"
        mine.parent.mkdir(parents=True)
        mine.write_text("personal")
        manage = lambda action: self.process(chosen, "-I", "-m", "helixio_ai", "skills", action,
                                             "--target", "claude", HOME=str(home),
                                             USERPROFILE=str(home))
        self.assertNotEqual(manage("install").returncode, 0)
        self.assertEqual(mine.read_text(), "personal")
        mine.unlink()
        installed = manage("install")
        self.assertEqual(installed.returncode, 0, installed.stderr)
        self.assertIn("/reload-skills", installed.stdout)
        self.assertNotIn("Restart", installed.stdout)
        self.assertFalse((home / ".agents").exists())
        shutil.rmtree(plugin_data)
        self.assertEqual(manage("verify").returncode, 0)
        recorded = re.search(r"Python executable `([^`]+)`", mine.read_text())[1]
        self.assertEqual(recorded, chosen)
        self.assertEqual(self.process(recorded, "-I", "-m", "helixio_ai", "tools").returncode, 0)

    # Valuation

    def test_swap_matches_the_engine(self):
        result = self.ask(SWAP)
        expected = json.loads(self.engine(
            "import datetime as d, json, helixio as h\n"
            "day = d.date(2026, 9, 25)\n"
            "q = dict(zip(('1Y','2Y','3Y','5Y','10Y','30Y'), (.04,.041,.042,.043,.044,.045)))\n"
            "m = h.MarketContext(day).with_recipe_quotes('USD', {'USD-SOFR-OIS': q})\n"
            "s = h.templates.get('USD-SOFR-OIS').vanilla_swap(day, '5Y', side='receiver',"
            " notional=1e7, fixed_rate=.04)\n"
            "r = h.Book([('s', s, 1.0)], market=m).report([h.risk.rates.DV01]).one('value')\n"
            "print(json.dumps([s.npv(m), r, h.__version__]))"))
        self.assertAlmostEqual(result["npv_usd"], expected[0], places=6)
        self.assertAlmostEqual(result["dv01_usd_per_bp"], expected[1], places=6)
        self.assertEqual(result["version"], expected[2])
        self.assertEqual(self.first["smoke"]["helixio_engine"], expected[2])
        self.assertEqual(result["trade"], {"side": "receiver", "tenor": "5Y",
                                           "notional_usd": 1e7, "fixed_percent": 4.0})
        self.assertEqual(self.verified(result), (0, {"consistent": True, "mismatches": []}))
        readme = (PLUGIN / "README.md").read_text()
        self.assertIn(f"USD {result['npv_usd']:,.2f}", readme)
        self.assertIn(f"USD {result['dv01_usd_per_bp']:,.2f}", readme)

    def test_bond_matches_the_engine(self):
        result = self.ask(BOND)
        expected = json.loads(self.engine(
            "import datetime as d, json, helixio as h\n"
            "day = d.date(2026, 9, 25)\n"
            "q = dict(zip(('1Y','2Y','3Y','5Y','10Y','30Y'), (.04,.041,.042,.043,.044,.045)))\n"
            "m = h.MarketContext(day).with_recipe_quotes('USD', {'USD-SOFR-OIS': q})\n"
            "b = h.products.fixed_rate_bond('USD', d.date(2025,5,15), d.date(2035,5,15),"
            " coupon=.045, frequency='Semiannual', day_count='ACT/ACT.ICMA', face=1e6)\n"
            "print(json.dumps([b.npv(m), b.accrued(day)]))"))
        self.assertAlmostEqual(result["npv_usd"], expected[0], places=6)
        self.assertAlmostEqual(result["accrued_per_100"], expected[1], places=9)
        self.assertAlmostEqual(result["dirty_per_100"], expected[0] / 1e4, places=9)
        self.assertEqual(self.verified(result)[0], 0)
        result["clean_per_100"] += 0.01
        self.assertEqual(self.verified(result)[0], 1)

    def test_incomplete_and_unsupported_requests_have_no_price(self):
        for text in ("Receive a 5Y USD SOFR swap for USD 10 million",
                     "4.5% USD fixed bond due 2035-05-15 face USD 1m",
                     "Receive fixed 4% on a 7Y USD SOFR swap for USD 10 million",
                     "Receive fixed 4% on a 5Y EUR ESTR swap for EUR 10 million",
                     "Price a Bermudan swaption"):
            with self.subTest(text):
                result = self.ask(text)
                self.assertIn(result["status"], ("needs_input", "error"))
                self.assertNotIn("npv_usd", result)
                self.assertEqual(self.verified(result)[0], 1)

    def test_confirmation_withholds_the_price(self):
        result = json.loads(self.engine(
            "import json\nfrom helixio_ai import request\n"
            "args = dict(side='receiver', tenor='5Y', notional_usd=1e7, fixed_percent=4.0)\n"
            "print(json.dumps(request('five year receiver, four percent, ten million',"
            " lambda _: ('price_sofr_swap', args))))"))
        self.assertEqual(result["status"], "needs_confirmation")
        self.assertNotIn("npv_usd", result)
        self.assertEqual(self.verified(result)[0], 1)

    def test_curve_residuals(self):
        result = self.ask("Build the synthetic USD SOFR curve")
        self.assertEqual([n["tenor"] for n in result["nodes"]],
                         ["1Y", "2Y", "3Y", "5Y", "10Y", "30Y"])
        self.assertEqual(self.verified(result)[0], 0)
        result["nodes"][2]["par_residual_usd_per_million"] = 0.5
        code, report = self.verified(result)
        self.assertEqual(code, 1)
        self.assertIn("node 3Y residual", report["mismatches"][0])

    def test_mixed_book(self):
        for texts, order in (((SWAP, BOND, FORWARD), "swap,bond,forward"),
                             ((FORWARD, SWAP, BOND), "forward,swap,bond")):
            result = self.ask("Risk: " + "; ".join(texts))
            self.assertEqual(self.verified(result, "--order", order)[0], 0)
            self.assertEqual(self.verified(result, "--order", "bond,swap,forward")[0], 1)
            self.assertNotEqual(result["dv01_usd_per_bp"], result["par_dv01_usd_per_bp"])
        result["npv_usd"] += 1
        self.assertEqual(self.verified(result)[0], 1)

    def test_documented_ask_commands_price(self):
        for text in re.findall(r"helixio_ai ask '([^']+)'", (SKILL / "SKILL.md").read_text()):
            self.assertEqual(self.verified(self.ask(text))[0], 0, text)

    # Connected market data. These run the CONNECTORS.md blocks as written.

    def connected(self, body):
        """Run the blocks with a counting fake in place of the live Terminal transport."""
        text = (PLUGIN / "CONNECTORS.md").read_text()
        blocks = dict(re.findall(r"<!-- test: (\w+) -->\n```python\n(.*?)```", text, re.DOTALL))
        self.assertEqual(set(blocks), {"plan", "live", "internal"})
        code = "\n".join([
            "import contextlib, datetime as dt, io, json, logging, socket, sys",
            "def refuse(*a, **k): raise AssertionError('network access')",
            "socket.socket.connect = refuse; socket.getaddrinfo = refuse",
            "sys.modules['xbbg'] = None; sys.modules['blpapi'] = None",
            "import helixio as hlx, helixio_connect as connect",
            f"blocks = json.loads({json.dumps(json.dumps(blocks))})",
            "original, fake, live = connect.BloombergSource, connect.FakeTransport(), []",
            "class Terminal(original):",
            "    def __init__(self, mapping=None, transport=None, **k):",
            "        if transport is None: live.append(1); transport = fake",
            "        super().__init__(mapping, transport=transport, **k)",
            "connect.BloombergSource = Terminal",
            "def refuse_dummy(*a, **k): raise AssertionError('synthetic substitution')",
            "connect.BloombergDummySource = refuse_dummy",
            "log = io.StringIO()",
            "logging.basicConfig(stream=log, level=logging.DEBUG, force=True)",
            "names = {}",
            "def step(name):",
            "    out = io.StringIO()",
            "    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):",
            "        exec(blocks[name], names)",
            "    return out.getvalue()",
            "day = dt.date(2026, 11, 17)",
            body,
        ])
        return self.engine(code)

    def test_planning_sends_nothing_and_matches_the_live_request(self):
        output = self.connected("""
planned = step('plan')
assert not live and not fake.requests, 'a request preceded approval'
assert 'HISTORY 2026-11-17 to 2026-11-17' in planned and 'USOSFR5 Curncy' in planned
assert 'PX_LAST' in planned and 'Estimated total:' in planned
assert 'npv' not in planned.lower()
fake = connect.synthetic_transport(day)
shown = step('live')
assert live and fake.requests == names['requests'], 'the plan differs from the live request'
assert 'Source: Bloomberg Terminal' in shown and 'Valuation date: 2026-11-17' in shown
assert 'NPV (USD):' in shown
rows = fake.history(['USOSFR5 Curncy'], ['PX_LAST'], day, day)
assert rows and not any(str(r.value) in shown + log.getvalue() for r in rows)
print('ok')""")
        self.assertIn("ok", output)

    def test_declined_request_never_reaches_the_source(self):
        self.assertIn("ok", self.connected("""
step('plan')
assert names['requests'] and any(hasattr(r, 'start') for r in names['requests'])
# The user declines here, so the live block never runs.
assert not live and not fake.requests
print('ok')"""))

    def test_seasoned_trade_plans_its_fixings(self):
        self.assertIn("ok", self.connected("""
step('plan')
start = dt.date(2026, 3, 2)
swap = hlx.templates.get('USD-SOFR-OIS').vanilla_swap(start, '5Y', side='receiver',
                                                    notional=1e7, fixed_rate=0.04)
requests = names['plan'](hlx.Book([('old', swap, 1.0)]), day)
spans = [(r.end - r.start).days for r in requests if hasattr(r, 'start')]
assert max(spans) > 200, spans
assert not live and not fake.requests
print('ok')"""))

    def test_unavailable_terminal_stops(self):
        self.assertIn("ok", self.connected("""
step('plan')
fake.fail('no Terminal')
try: step('live')
except hlx.SourceError as error: assert 'no Terminal' in str(error)
else: raise AssertionError('expected a source error')
print('ok')"""))

    def test_missing_close_and_quotes_stop(self):
        self.assertIn("ok", self.connected("""
step('plan')
complete = connect.synthetic_transport(day)
class Partial:
    def reference(self, *a, **k): return complete.reference(*a, **k)
    def bulk(self, *a, **k): return complete.bulk(*a, **k)
    def history(self, *a, **k):
        return [r for r in complete.history(*a, **k) if r.security != 'USOSFR5 Curncy']
fake = Partial()
shown = step('live')
assert 'PRICE WITHHELD' in shown and 'USD-SOFR-OIS:5Y' in shown and 'NPV' not in shown, shown
assert 'Source: Bloomberg Terminal' in shown
class Closed:
    def __getattr__(self, name): raise AssertionError('a second download')
fake = names['live_source']._given = Closed()
accepted = names['value_with_accepted_gaps'](names['live_book'], day, names['live_source'])
assert isinstance(accepted, float) and names['live_source'].last_report.omitted
class Failing(Partial):
    def history(self, *a, **k): raise connect.BloombergError('no session')
fake = Failing()
try: step('live')
except hlx.SourceError as error: assert 'no session' in str(error)
else: raise AssertionError('expected a source failure')
for fake in (connect.synthetic_transport(dt.date(2026, 11, 16)), connect.FakeTransport()):
    try: step('live')
    except hlx.SnapshotError as error: assert error.gaps.to_dict()['key']
    else: raise AssertionError('expected missing data')
print('ok')"""))

    def test_substitutions_reported_on_every_fetch_without_logs(self):
        self.assertIn("ok", self.connected("""
from helixio_connect.completeness import FetchReport, QuoteIssue
step('plan')
fake = connect.synthetic_transport(day)
step('live')
class Carried(original):
    @property
    def last_report(self):
        issue = QuoteIssue('strip', 'DEPOSIT:ON', None, 'substituted', 'prior print')
        return FetchReport(day, (issue,))
source = Carried(transport=fake)
for exact in (False, False, True):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        names['value'](names['build_book'](), day, source, 'Test', exact=exact)
    shown = out.getvalue()
    assert 'Substitution: DEPOSIT:ON prior print' in shown, shown
    assert ('NPV (USD):' in shown) != exact, shown
print('ok')"""))

    def test_logging_is_supplementary(self):
        self.assertIn("ok", self.connected("""
step('plan')
class Noisy:
    text = ''
    def __init__(self): self.inner = connect.synthetic_transport(day)
    def reference(self, *a, **k): return self.inner.reference(*a, **k)
    def bulk(self, *a, **k): return self.inner.bulk(*a, **k)
    def history(self, *a, **k):
        logging.getLogger('helixio_connect.bloomberg.engine').warning(self.text)
        return self.inner.history(*a, **k)
fake = Noisy()
Noisy.text = 'X has no print on 2026-11-17; X carries its print of 2026-11-16'
shown = step('live')
assert 'NPV (USD):' in shown and 'Connect warnings:' in shown, shown
fake = Noisy()
Noisy.text = 'Bloomberg may impose daily, monthly or other historical download limits.'
assert 'NPV (USD):' in step('live')
print('ok')"""))

    def test_internal_api_never_opens_bloomberg(self):
        self.assertIn("ok", self.connected("""
step('plan'); step('internal')
fake = connect.synthetic_transport(day); step('live'); live.clear(); fake = connect.FakeTransport()
mapping = connect.Mapping.from_toml('''
[[strip]]
template = "USD-SOFR-OIS"
locator = "5Y"
security = "desk_5y"
field = "close"
scale = 0.01
[[strip]]
template = "USD-SOFR-OIS"
locator = "10Y"
security = "desk_10y"
field = "close"
scale = 0.01
[[recipe]]
key = "USD"
currency = "USD"
discount = [["swaps", "USD-SOFR-OIS"]]
projection = { SOFR = "telescoping" }
''')
book = names['build_book']
planned = names['plan_internal'](book(), day, 'http://127.0.0.1:9', mapping)
assert {s for r in planned for s in r.securities} == {'desk_5y', 'desk_10y'}, planned
source = names['internal_source']('http://127.0.0.1:9', mapping)
assert not source.transport_built and not live
offline = connect.FakeTransport()
for s, v in (('desk_5y', 3.95), ('desk_10y', 4.1)):
    offline.set_history(s, 'close', day, v)
out = io.StringIO()
with contextlib.redirect_stdout(out):
    desk = connect.CustomApiSource('http://127.0.0.1:9', mapping=mapping, transport=offline)
    names['value'](book(), day, desk, 'Desk API')
assert 'Source: Desk API' in out.getvalue() and 'NPV (USD):' in out.getvalue(), out.getvalue()
assert not live and not fake.requests
print('ok')"""))


if __name__ == "__main__":
    unittest.main()
