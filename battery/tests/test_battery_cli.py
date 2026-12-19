"""pingoblin_battery.cli: the pingoblin-battery command."""

import contextlib
import io
import json
import unittest
from unittest import mock

import bt_helpers  # noqa: F401
from bt_sim import FakeBus, FakeINA226
from pingoblin_battery import bus as bus_mod
from pingoblin_battery import cli


def run(argv, bus):
    out = io.StringIO()
    with mock.patch.object(bus_mod, "LinuxI2C", lambda n=1: bus), contextlib.redirect_stdout(out):
        code = cli.main(argv)
    return code, out.getvalue()


class CliTests(unittest.TestCase):
    def setUp(self):
        self.bus = FakeBus({0x41: FakeINA226(), 0x45: FakeINA226()})
        self.bus.devices[0x41].set_pack(7.40, -1.2)
        self.bus.devices[0x45].set_pack(8.00, 0.8)

    def test_scan(self):
        code, out = run(["scan"], self.bus)
        self.assertEqual(code, 0)
        self.assertEqual(out.split(), ["0x41", "0x45"])

    def test_scan_none(self):
        code, out = run(["scan"], FakeBus({}))
        self.assertEqual(code, 1)
        self.assertIn("No pack monitor", out)

    def test_status_default_command(self):
        code, out = run([], self.bus)
        self.assertEqual(code, 0)
        lines = out.strip().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertIn("7.40 V", lines[0])
        self.assertIn("-1.200 A", lines[0])
        self.assertIn("h to empty", lines[0])
        self.assertIn("h to full", lines[1])

    def test_status_one_address(self):
        code, out = run(["status", "--address", "0x45", "--pack", "quad", "--cell-mah", "2500"], self.bus)
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("0x45"))

    def test_status_address_not_answering(self):
        code, out = run(["status", "--address", "0x40"], self.bus)
        self.assertEqual(code, 0)
        self.assertIn("no answer", out)

    def test_status_none_found(self):
        code, out = run(["status"], FakeBus({}))
        self.assertEqual(code, 1)

    def test_json(self):
        code, out = run(["json"], self.bus)
        data = json.loads(out)
        self.assertEqual([d["address"] for d in data], [0x41, 0x45])

    def test_watch(self):
        with mock.patch.object(cli.time, "sleep", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                run(["watch", "5"], self.bus)

    def test_usage_errors(self):
        for argv in (["frobnicate"], ["--pack", "triple"], ["--cell-mah", "lots"], ["--address", "x"]):
            with self.subTest(argv=argv):
                code, out = run(argv, self.bus)
                self.assertEqual(code, 2)
                self.assertTrue(out)


if __name__ == "__main__":
    unittest.main()
