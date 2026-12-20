"""Power with the pack's own I²C monitor (PinGoblin Battery Pack Ver 1.3 and later)."""

import json
import unittest

import helpers
from helpers import BoardTestCase
from bt_sim import FakeINA226
from pingoblin_battery import Pack
from power_hat import Power
from sim import FakeI2C


class PackCase(BoardTestCase):
    def make_with_pack(self, address=0x41, **kw):
        """Simulated HAT on mains, with a pack monitor at `address` (None: no monitor)."""
        bus = FakeI2C()
        helpers.mains(bus)
        bus.stusb.set_attached()
        bus.stusb.set_contract(2, 3.0)
        if address is not None:
            bus.devices[address] = FakeINA226()
        kw.setdefault("pi_monitor", False)
        return bus, Power(bus, **kw)


class PackMonitorTests(PackCase):

    def test_off_by_default(self):
        bus, hat = self.make()
        s = self.run_for(hat, 4)
        self.assertIsNone(hat.pack)
        self.assertFalse(s.pack_ok)
        self.assertIsNone(s.pack_voltage)
        self.assertIsNone(s.lead_resistance)
        self.assertNotIn("Pack monitor", hat.report(s))
        self.assertNoFault(s, "BUS_PACK_MISSING")

    def test_auto_finds_the_pack(self):
        bus, hat = self.make_with_pack(0x45, pack_monitor=True)
        self.assertEqual(hat.pack.address, 0x45)
        bus.devices[0x45].set_pack(7.82, 1.0)
        s = self.run_for(hat, 4)
        self.assertTrue(s.pack_ok)
        self.assertAlmostEqual(s.pack_voltage, 7.82, places=3)
        self.assertAlmostEqual(s.pack_current, 1.0, places=3)
        self.assertIn("Pack monitor : 7.82 V  +1.00 A", hat.report(s))
        d = s.to_dict()
        json.dumps(d)
        self.assertTrue(d["pack_ok"])

    def test_auto_with_no_pack_keeps_trying_the_default(self):
        bus, hat = self.make_with_pack(None, pack_monitor=True)
        self.assertEqual(hat.pack.address, 0x41)
        s = self.run_for(hat, 4)
        self.assertNoFault(s, "BUS_PACK_MISSING")        # held for 10 s first
        s = self.run_for(hat, 12)
        self.assertFault(s, "BUS_PACK_MISSING")
        self.assertIn("not answering at 0x41", hat.report(s))
        bus.devices[0x41] = FakeINA226()                  # header plugged in
        s = self.run_for(hat, 2)
        self.assertTrue(s.pack_ok)
        self.assertNoFault(s, "BUS_PACK_MISSING")

    def test_address_and_pack_object(self):
        bus, hat = self.make_with_pack(0x40, pack_monitor=0x40, cells_parallel=2)
        self.assertEqual(hat.pack.address, 0x40)
        self.assertEqual(hat.pack.spec.parallel, 2)
        mine = Pack(bus, 0x40)
        self.assertIs(Power(bus, pi_monitor=False, pack_monitor=mine).pack, mine)
        self.assertIsNone(Power(bus, pi_monitor=False, pack_monitor=False).pack)

    def test_monitor_failure_is_reported_not_raised(self):
        bus, hat = self.make_with_pack(pack_monitor=0x41)
        self.run_for(hat, 4)
        bus.devices[0x41].fail = True
        s = self.run_for(hat, 12)
        self.assertFalse(s.pack_ok)
        self.assertFault(s, "BUS_PACK_MISSING")
        self.assertTrue(s.charger_ok)                     # the HAT carries on


class OutputOpenTests(PackCase):
    def absent(self, bus):
        bus.bq.set_status(vbus=True, pg=True, chg=0, vbat_present=False)
        helpers.set_adc(bus, vbat=0, ibat=0)

    def test_cells_charged_but_nothing_at_the_hat(self):
        bus, hat = self.make_with_pack(pack_monitor=0x41)
        bus.devices[0x41].set_pack(7.70, 0.0)
        self.absent(bus)
        s = self.run_for(hat, 8)
        self.assertFault(s, "PACK_OUTPUT_OPEN")
        self.assertNoFault(s, "BAT_ABSENT")

    def test_pack_reads_low_too_means_absent(self):
        bus, hat = self.make_with_pack(pack_monitor=0x41)
        bus.devices[0x41].set_pack(0.0, 0.0)              # switched off: the monitor sees the same as the HAT
        self.absent(bus)
        s = self.run_for(hat, 8)
        self.assertFault(s, "BAT_ABSENT")
        self.assertNoFault(s, "PACK_OUTPUT_OPEN")

    def test_without_monitor_absent(self):
        bus, hat = self.make()
        self.absent(bus)
        self.assertFault(self.run_for(hat, 8), "BAT_ABSENT")


class LeadResistanceTests(PackCase):
    def setup_discharge(self, pack_v, hat_v=7.40, amps=2.0):
        bus, hat = self.make_with_pack(pack_monitor=0x41)
        helpers.battery(bus, vbat=int(hat_v * 1000), ibat=int(-amps * 1000))
        bus.devices[0x41].set_pack(pack_v, -amps)
        return bus, hat

    def test_normal_lead(self):
        bus, hat = self.setup_discharge(7.46)              # 30 mOhm
        s = self.run_for(hat, 120)
        self.assertAlmostEqual(s.lead_resistance, 0.030, delta=0.002)
        self.assertNoFault(s, "PACK_LEAD_RESISTANCE_HIGH")
        self.assertIn("Pack lead R  : 30 mOhm", hat.report(s))

    def test_high_lead_resistance(self):
        bus, hat = self.setup_discharge(7.64)              # 120 mOhm
        s = self.run_for(hat, 30)
        self.assertNoFault(s, "PACK_LEAD_RESISTANCE_HIGH")  # held for 60 s
        s = self.run_for(hat, 60)
        self.assertFault(s, "PACK_LEAD_RESISTANCE_HIGH")
        self.assertAlmostEqual(s.lead_resistance, 0.120, delta=0.005)

    def test_while_charging(self):
        bus, hat = self.make_with_pack(pack_monitor=0x41)
        helpers.mains(bus, vbat=8000, ibat=1500)
        bus.devices[0x41].set_pack(7.94, 1.5)              # 40 mOhm, the HAT side higher
        s = self.run_for(hat, 30)
        self.assertAlmostEqual(s.lead_resistance, 0.040, delta=0.003)

    def test_needs_steady_current_of_one_amp(self):
        bus, hat = self.setup_discharge(7.43, amps=0.6)
        s = self.run_for(hat, 30)
        self.assertIsNone(s.lead_resistance)
        # a load step between polls gives no sample
        bus, hat = self.setup_discharge(7.46)
        hat.poll()
        self.clock.advance(2)
        helpers.set_adc(bus, ibat=-3000)
        bus.devices[0x41].set_pack(7.49, -3.0)
        self.assertIsNone(hat.poll().lead_resistance)

    def test_implausible_samples_ignored(self):
        bus, hat = self.setup_discharge(5.0)               # negative: a stale or wrong reading
        self.assertIsNone(self.run_for(hat, 20).lead_resistance)


if __name__ == "__main__":
    unittest.main()
