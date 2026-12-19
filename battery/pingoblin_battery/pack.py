"""This module reads a PinGoblin Battery Pack DUAL or QUAD over I²C.

Packs from Ver 1.3 have an INA226 monitor on a 4-pin header (GND, VCC, SDA, SCL). It
measures the cell voltage and the pack current; [`Pack`][pingoblin_battery.pack.Pack] turns
those into state of charge, time to empty and time to full with a
[`BatteryMonitor`][pingoblin_battery.monitor.BatteryMonitor].

The monitor runs from the host's VCC pin (3.3 V or 5 V), not from the cells. Its readings
are only valid while the pack's protection is on: with the switch OFF or a cut-off tripped,
the pack's negative side floats and the readings mean nothing.

| Address switch 1 | Address switch 2 | Address |
|---|---|---|
| OFF | OFF | 0x41 (as supplied) |
| ON | OFF | 0x40 |
| OFF | ON | 0x45 |
| ON | ON | 0x44 |
"""

import json

from .bus import BusError, DeviceNotFound, open_bus
from .ina226 import INA226
from .monitor import BatteryMonitor
from .packs import pack_spec
from ._compat import now_s

DEFAULT_ADDRESS = 0x41
"""Address of a pack with both address switches OFF, as supplied."""
ADDRESSES = (0x41, 0x40, 0x45, 0x44)
"""Every address the pack's switches can set, the default first."""


def find_packs(i2c, addresses=ADDRESSES):
    """List the addresses where a pack monitor answers.

    Each address is confirmed by the INA226's ID registers, so another chip at the same
    address (an SHT3x humidity sensor at 0x44, say) is not mistaken for a pack.

    Args:
        i2c: Object with MicroPython `machine.I2C` memory methods.
        addresses: Addresses to try.

    Returns:
        The addresses that hold an INA226, in the order tried.

    Example:
        ```python
        from pingoblin_battery import LinuxI2C, find_packs

        print([hex(a) for a in find_packs(LinuxI2C(1))])     # ['0x41']
        ```
    """
    found = []
    for a in addresses:
        try:
            INA226(i2c, a, configure=False)
            found.append(a)
        except DeviceNotFound:
            pass
    return found


class PackStatus:
    """Everything read or worked out in one [`Pack.poll()`][pingoblin_battery.pack.Pack.poll].

    Values are `None` when the monitor did not answer.

    Attributes:
        time (float): Monotonic seconds.
        ok (bool): The monitor answered.
        address (int): Monitor address.
        voltage (float | None): Cell stack voltage at the shunt (V).
        cell_voltage (float | None): Average cell voltage (V).
        current (float | None): Pack current (A); positive = charging.
        power (float | None): Power from the pack (W); negative while charging.
        charging (bool): Charge current above 20 mA.
        discharging (bool): Discharge current above 20 mA.
        soc (float | None): State of charge (%).
        remaining_mah (float | None): Remaining charge (mAh).
        capacity_mah (float | None): Capacity (mAh), learned or rated.
        time_to_empty_h (float | None): Hours to empty at the present current.
        time_to_full_h (float | None): Hours to full at the present current.
        resistance (float | None): Cell-path resistance (Ω), from load steps.
        low (bool): State of charge at or below 15 %.
        should_shutdown (bool): Discharging and at or below the low-battery limits: stop the load now.

    Example:
        ```python
        s = pack.poll()
        if s.ok:
            print("%.2f V %+.2f A %.0f %%" % (s.voltage, s.current, s.soc))
        ```
    """

    def __init__(self, t=None, address=DEFAULT_ADDRESS):
        self.time = t
        self.ok = False
        self.address = address
        self.voltage = self.cell_voltage = self.current = self.power = None
        self.charging = False
        self.discharging = False
        self.soc = None
        self.remaining_mah = None
        self.capacity_mah = None
        self.time_to_empty_h = None
        self.time_to_full_h = None
        self.resistance = None
        self.low = False
        self.should_shutdown = False

    def to_dict(self):
        """Convert to a JSON-serialisable dictionary.

        Returns:
            Every attribute by name.

        Example:
            ```python
            import json

            print(json.dumps(pack.poll().to_dict()))
            ```
        """
        keys = ("time", "ok", "address", "voltage", "cell_voltage", "current", "power", "charging",
                "discharging", "soc", "remaining_mah", "capacity_mah", "time_to_empty_h", "time_to_full_h",
                "resistance", "low", "should_shutdown")
        return {k: getattr(self, k) for k in keys}

    def __repr__(self):
        if not self.ok:
            return "PackStatus(0x%02X: no answer)" % self.address
        soc = "--" if self.soc is None else "%.0f%%" % self.soc
        return "PackStatus(0x%02X: %.2f V, %+.3f A, %s)" % (self.address, self.voltage, self.current, soc)


class Pack:
    """A PinGoblin Battery Pack DUAL or QUAD read through its I²C monitor.

    Works with any host: a Raspberry Pi, or a MicroPython board such as a Pico or ESP32.
    Call [`poll()`][pingoblin_battery.pack.Pack.poll] every 1–5 s so the charge count keeps up.

    Args:
        i2c: Object with MicroPython `machine.I2C` memory methods. Defaults to
            `/dev/i2c-<bus>` on Linux; required on MicroPython.
        address: Monitor address set by the pack's switches.
        pack: `"dual"`, `"quad"` or a [`PackSpec`][pingoblin_battery.packs.PackSpec].
        cell_capacity_mah: Rated capacity of one cell (mAh).
        full_cell_voltage: Cell voltage your charger stops at, which counts as 100 % (V):
            4.10 for the PinGoblin 2S Battery Power HAT+ at its default 8.2 V.
        shunt_ohm: Shunt resistance (Ω): 5 mΩ on the packs.
        averaging: Samples the INA226 averages per reading.
        low_battery_soc: While discharging, `should_shutdown` becomes true at or below this
            state of charge (%).
        low_battery_voltage: While discharging, `should_shutdown` becomes true at or below
            this pack voltage (V).
        state_file: JSON file that keeps the learned battery data between runs. `None`
            keeps it in memory only.
        required: Raise if the monitor does not answer now. With `False`,
            [`poll()`][pingoblin_battery.pack.Pack.poll] keeps trying.
        bus: Linux I²C bus number, used when `i2c` is `None`.

    Raises:
        DeviceNotFound: `required` is true and no INA226 answers at `address`.
        ValueError: `pack` is not a known pack.

    Attributes:
        spec (PackSpec): Pack ratings.
        ina (INA226 | None): Monitor driver, `None` while it is not answering.
        battery (BatteryMonitor): State-of-charge, capacity and resistance model.

    Example:
        ```python
        from pingoblin_battery import Pack

        pack = Pack(pack="quad", cell_capacity_mah=3000)
        print(pack.poll())
        ```
    """

    FULL_MARGIN = 0.03        # V per cell below full that still counts as full at taper
    TAPER_C = 0.05            # taper current, fraction of capacity (C/20)

    def __init__(self, i2c=None, address=DEFAULT_ADDRESS, pack="dual", cell_capacity_mah=3000.0,
                 full_cell_voltage=4.10, shunt_ohm=0.005, averaging=64, low_battery_soc=5.0,
                 low_battery_voltage=6.2, state_file=None, required=True, bus=1):
        self.spec = pack_spec(pack)
        self.i2c = i2c if i2c is not None else open_bus(bus)
        self.address = address
        self.shunt_ohm = shunt_ohm
        self.averaging = averaging
        self.low_battery_soc = low_battery_soc
        self.low_battery_voltage = low_battery_voltage
        self.state_file = state_file
        self.battery = BatteryMonitor(self.spec.series, self.spec.parallel, cell_capacity_mah, full_cell_voltage)
        self._last_save = None
        self.ina = None
        self._connect()
        if self.ina is None and required:
            raise DeviceNotFound("no pack monitor at 0x%02X: check the 4-pin header, its VCC and the "
                                 "address switches (found: %s)"
                                 % (address, ", ".join("0x%02X" % a for a in find_packs(self.i2c)) or "none"))
        self._load_state()

    def _connect(self):
        try:
            self.ina = INA226(self.i2c, self.address, self.shunt_ohm, self.averaging)
        except (DeviceNotFound, BusError):
            self.ina = None

    def read(self):
        """Read the monitor once, without updating the battery model.

        Returns:
            `(volts, amps)`: cell stack voltage and pack current, positive = charging.

        Raises:
            BusError: The monitor did not answer.
            DeviceNotFound: The monitor is not connected.

        Example:
            ```python
            v, i = pack.read()
            ```
        """
        if self.ina is None:
            self._connect()
            if self.ina is None:
                raise DeviceNotFound("no pack monitor at 0x%02X" % self.address)
        vbus, vsh = self.ina.read()
        # IN+ is the cell side of the shunt: discharge current reads positive on the chip.
        return vbus + vsh, -vsh / self.shunt_ohm

    def poll(self):
        """Read the monitor and update the state of charge.

        A monitor that does not answer gives a status with `ok` false rather than an
        exception, and is reconnected on the next poll.

        Returns:
            The new [`PackStatus`][pingoblin_battery.pack.PackStatus].

        Example:
            ```python
            s = pack.poll()
            print(s.voltage, s.current, s.soc)
            ```
        """
        t = now_s()
        s = PackStatus(t, self.address)
        b = self.battery
        try:
            v, i = self.read()
        except (BusError, DeviceNotFound):
            self.ina = None
            b.update(t, 0.0, 0.0, present=False)
            return s
        s.ok = True
        s.voltage = v
        s.cell_voltage = v / self.spec.series
        s.current = i
        s.power = -v * i
        s.charging = i > 0.02
        s.discharging = i < -0.02
        cap_a = b.capacity_mah / 1000.0
        full = s.cell_voltage >= b.full_cell_voltage - self.FULL_MARGIN and -0.02 < i < self.TAPER_C * cap_a
        b.update(t, v, i, charge_done=full)
        s.soc = b.soc
        s.remaining_mah = b.remaining_mah
        s.capacity_mah = b.capacity_mah
        s.resistance = b.resistance
        s.time_to_empty_h = b.time_to_empty_h(i)
        s.time_to_full_h = b.time_to_full_h(i)
        s.low = s.soc is not None and s.soc <= 15
        s.should_shutdown = s.discharging and ((s.soc is not None and s.soc <= self.low_battery_soc)
                                               or v <= self.low_battery_voltage)
        if self.state_file and (self._last_save is None or t - self._last_save > 300):
            self.save_state()
        return s

    def new_cells_fitted(self):
        """Forget the learned capacity, resistance and charge count after fitting new cells.

        Example:
            ```python
            pack.new_cells_fitted()
            ```
        """
        b = self.battery
        b.reset_learning()
        b.soc = None
        b.remaining_mah = None
        b.anchored = False
        self.save_state()

    def _load_state(self):
        if not self.state_file:
            return
        try:
            with open(self.state_file) as f:
                # The pack may have been used elsewhere since: start the charge from its voltage.
                self.battery.from_dict(json.load(f).get("battery", {}), restore_soc=False)
        except (OSError, ValueError):
            pass

    def save_state(self):
        """Write the learned battery data to `state_file`, if one is set.

        Errors writing the file are ignored: the data is kept in memory.

        Example:
            ```python
            pack.save_state()
            ```
        """
        self._last_save = now_s()
        if not self.state_file:
            return
        try:
            with open(self.state_file, "w") as f:
                json.dump({"battery": self.battery.to_dict()}, f)
        except OSError:
            pass
