"""Packaging, typing, documentation and portability checks for pingoblin_battery.

- one version everywhere, and the MicroPython file list is complete;
- every module has a type stub with the same public names, plus py.typed;
- every module has an API reference page and a docstring, and every docstring example runs;
- the modules shipped to MicroPython import nothing CPython-only, and need nothing from power_hat.
"""

import ast
import contextlib
import importlib
import io
import json
import os
import re
import unittest
from unittest import mock

import bt_helpers
from bt_sim import FakeBus, MemoryBus

PKG = os.path.join(bt_helpers.ROOT, "pingoblin_battery")
LINUX_ONLY = {"cli"}
MODULES = sorted(f[:-3] for f in os.listdir(PKG) if f.endswith(".py"))
MP_MODULE_IMPORTS = {"sys", "time", "json", "micropython"}   # all exist on MicroPython
DOCS = os.path.join(os.path.dirname(bt_helpers.ROOT), "docs", "battery")
BLOCK = re.compile(r"```python\n(.*?)```", re.S)


def _tree(path):
    with open(path) as f:
        return ast.parse(f.read(), path)


def _public_names(tree):
    names = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names.update(t.id for t in node.targets if isinstance(t, ast.Name))
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return {n for n in names if not n.startswith("_")}


class VersionTests(unittest.TestCase):
    def test_versions_agree(self):
        import pingoblin_battery
        with open(os.path.join(bt_helpers.ROOT, "pyproject.toml")) as f:
            py = re.search(r'^version = "([^"]+)"', f.read(), re.M).group(1)
        with open(os.path.join(bt_helpers.ROOT, "micropython", "package.json")) as f:
            mp = json.load(f)["version"]
        self.assertEqual({py, mp}, {pingoblin_battery.__version__})

    def test_package_json_lists_every_module(self):
        with open(os.path.join(bt_helpers.ROOT, "micropython", "package.json")) as f:
            pkg = json.load(f)
        self.assertEqual(pkg["deps"], [])
        listed = {dest for dest, _ in pkg["urls"]}
        expected = {"pingoblin_battery/%s.py" % m for m in MODULES if m not in LINUX_ONLY}
        self.assertEqual(listed, expected)
        for dest, src in pkg["urls"]:
            self.assertEqual(src, "github:PinGoblin/Battery_Power_HAT/battery/" + dest)


class TypingTests(unittest.TestCase):
    def test_py_typed_marker(self):
        self.assertTrue(os.path.exists(os.path.join(PKG, "py.typed")))

    def test_every_module_has_a_matching_stub(self):
        for name in MODULES:
            with self.subTest(module=name):
                stub = os.path.join(PKG, name + ".pyi")
                self.assertTrue(os.path.exists(stub), "missing " + name + ".pyi")
                if name == "__init__":
                    continue
                missing = _public_names(_tree(os.path.join(PKG, name + ".py"))) - _public_names(_tree(stub))
                self.assertEqual(missing, set(), "public names missing from the stub")

    def test_package_exports_match_stub(self):
        import pingoblin_battery
        exported = set()
        for node in _tree(os.path.join(PKG, "__init__.pyi")).body:
            if isinstance(node, ast.ImportFrom):
                exported.update(a.asname or a.name for a in node.names)
        for name in exported:
            with self.subTest(name=name):
                self.assertTrue(hasattr(pingoblin_battery, name))


@unittest.skipUnless(os.path.isdir(DOCS), "documentation is not in this checkout")
class DocsTests(unittest.TestCase):
    def test_every_module_has_a_reference_page(self):
        pages = ""
        for dirpath, _, files in os.walk(DOCS):
            for f in files:
                with open(os.path.join(dirpath, f)) as fh:
                    pages += fh.read()
        for name in MODULES:
            if name.startswith("_"):
                continue
            with self.subTest(module=name):
                self.assertIn("::: pingoblin_battery." + name, pages)

    def test_no_ups_in_pack_names(self):
        for dirpath, _, files in os.walk(DOCS):
            for f in files:
                with open(os.path.join(dirpath, f)) as fh:
                    self.assertNotIn("UPS", fh.read(), f)


class DocstringTests(unittest.TestCase):
    def test_every_module_has_a_docstring(self):
        for name in MODULES:
            with self.subTest(module=name):
                self.assertTrue(ast.get_docstring(_tree(os.path.join(PKG, name + ".py"))))

    def test_every_docstring_example_runs(self):
        from pingoblin_battery import BatteryMonitor, INA226, I2CDevice, Pack, DUAL
        import pingoblin_battery
        import time
        examples = []
        for mod in MODULES:
            for node in ast.walk(_tree(os.path.join(PKG, mod + ".py"))):
                if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                    doc = ast.get_docstring(node) or ""
                    if "Example:" in doc:
                        for i, code in enumerate(BLOCK.findall(doc.split("Example:", 1)[1])):
                            examples.append(("%s.%s[%d]" % (mod, node.name, i), code))
        self.assertGreater(len(examples), 50)

        class FakeLinuxI2C(FakeBus):
            def __init__(self, bus=1):
                super().__init__()

            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

            def close(self):
                pass

        class FakeMemory(MemoryBus):
            def close(self):
                pass

            def scan(self):
                return sorted(self.mem)

        patches = [mock.patch.object(pingoblin_battery, "LinuxI2C", FakeLinuxI2C),
                   mock.patch("pingoblin_battery.bus.LinuxI2C", FakeLinuxI2C),
                   mock.patch("pingoblin_battery.pack.open_bus", lambda bus=1: FakeLinuxI2C())]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        for name, code in examples:
            lines = code.split("\n")
            pad = min((len(ln) - len(ln.lstrip()) for ln in lines if ln.strip()), default=0)
            code = "\n".join(ln[pad:] for ln in lines)
            bus = FakeLinuxI2C()
            bm = BatteryMonitor(parallel=1, cell_capacity_mah=3000)
            bm.update(time.monotonic(), vbat=7.6, ibat=-1.2)
            # The register helpers' examples use 8- and 32-bit registers: give them plain memory.
            regs = FakeMemory((0x41, 0x28)) if name.startswith("bus.") and "LinuxI2C" not in code else bus
            ns = {"pack": Pack(bus), "ina": INA226(bus), "i2c": regs, "bm": bm, "saved": bm.to_dict(),
                  "dev": I2CDevice(regs, 0x41, "INA226"), "I2CDevice": I2CDevice, "time": time, "DUAL": DUAL}
            with self.subTest(example=name), contextlib.redirect_stdout(io.StringIO()):
                if "from machine import" in code:
                    continue                                  # MicroPython-only
                exec(compile(code, name, "exec"), ns)


class PortabilityTests(unittest.TestCase):
    """Modules that MicroPython installs must import cleanly there, and stand alone."""

    def test_module_level_imports(self):
        for name in MODULES:
            if name in LINUX_ONLY:
                continue
            tree = _tree(os.path.join(PKG, name + ".py"))
            nodes = list(tree.body)
            for node in tree.body:
                if isinstance(node, ast.Try):
                    nodes += node.body + [h for hd in node.handlers for h in hd.body]
            imported = set()
            for node in nodes:
                if isinstance(node, ast.Import):
                    imported.update(a.name.split(".")[0] for a in node.names)
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    imported.add(node.module.split(".")[0])
            with self.subTest(module=name):
                self.assertLessEqual(imported, MP_MODULE_IMPORTS)

    def test_never_imports_power_hat(self):
        for name in MODULES:
            with open(os.path.join(PKG, name + ".py")) as f:
                self.assertNotIn("import power_hat", f.read())
                f.seek(0)
                self.assertNotIn("from power_hat", f.read())

    def test_no_cpython_only_syntax(self):
        for name in MODULES:
            if name in LINUX_ONLY:
                continue
            tree = _tree(os.path.join(PKG, name + ".py"))
            with self.subTest(module=name):
                for node in ast.walk(tree):
                    self.assertNotIsInstance(node, ast.NamedExpr)
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        self.assertIsNone(node.returns, "annotations belong in the .pyi stub")
                        for a in node.args.args + node.args.kwonlyargs:
                            self.assertIsNone(a.annotation, "annotations belong in the .pyi stub")

    def test_all_modules_import(self):
        for name in MODULES:
            with self.subTest(module=name):
                importlib.import_module("pingoblin_battery" if name == "__init__" else "pingoblin_battery." + name)


if __name__ == "__main__":
    unittest.main()
