"""Runs every scenario in tests/bt_scenarios.py as its own unittest test.

bt_scenarios.py stays framework-free so it also runs under MicroPython.
"""

import unittest

import bt_helpers  # noqa: F401  (sets up sys.path)
import bt_scenarios
from pingoblin_battery import pack as pack_mod


class ScenarioTests(unittest.TestCase):
    def setUp(self):
        self._real_now = pack_mod.now_s
        pack_mod.now_s = bt_scenarios.CLOCK
        bt_scenarios.CLOCK.t = 1000.0

    def tearDown(self):
        pack_mod.now_s = self._real_now


def _make(fn):
    def test(self):
        fn()
    test.__name__ = "test_" + fn.__name__
    return test


for _fn in bt_scenarios.TESTS:
    setattr(ScenarioTests, "test_" + _fn.__name__, _make(_fn))


class ScenarioScriptTests(unittest.TestCase):
    def test_script_runs(self):
        import contextlib
        import io
        real = pack_mod.now_s
        try:
            with contextlib.redirect_stdout(io.StringIO()) as out:
                self.assertEqual(bt_scenarios.main(), 0)
        finally:
            pack_mod.now_s = real
        self.assertIn("0 failed", out.getvalue())


if __name__ == "__main__":
    unittest.main()
