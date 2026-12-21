"""This module drives the TI INA226 current and voltage monitor.

The PinGoblin Battery Pack DUAL and QUAD (Ver 1.3 and later) carry an INA226 with a
5 mΩ shunt on the cell side of the fuse. Most programs use
[`Pack`][pingoblin_battery.pack.Pack], which wraps this driver.
"""

from ._compat import const
from .bus import I2CDevice, BusError, DeviceNotFound

REG_CONFIG = const(0x00)
REG_SHUNT = const(0x01)
REG_BUS = const(0x02)
REG_POWER = const(0x03)
REG_CURRENT = const(0x04)
REG_CALIBRATION = const(0x05)
REG_MANUFACTURER_ID = const(0xFE)
REG_DIE_ID = const(0xFF)

MANUFACTURER_ID = 0x5449
"""Value of the manufacturer ID register: "TI" in ASCII."""
DIE_ID = 0x2260
"""Value of the die ID register on the INA226."""

SHUNT_LSB = 2.5e-6     # V
BUS_LSB = 1.25e-3      # V
CURRENT_LSB = 0.0005   # A, sets the calibration value; 16.38 A full scale

AVERAGING = (1, 4, 16, 64, 128, 256, 512, 1024)
"""Allowed numbers of samples averaged per reading."""
CONVERSION_US = (140, 204, 332, 588, 1100, 2116, 4156, 8244)
"""Allowed conversion times (µs) for each shunt and bus sample."""


class INA226:
    """Driver for one INA226.

    Creating the object checks the chip's ID registers and, with `configure`, sets
    continuous shunt and bus conversion with the given averaging.

    Args:
        i2c: Object with MicroPython `machine.I2C` memory methods.
        address: 7-bit address, 0x40 to 0x4F.
        shunt_ohm: Shunt resistance (Ω).
        averaging: Samples averaged per reading: one of
            [`AVERAGING`][pingoblin_battery.ina226.AVERAGING].
        conversion_us: Conversion time per sample (µs): one of
            [`CONVERSION_US`][pingoblin_battery.ina226.CONVERSION_US].
        configure: Write the configuration and calibration now.

    Raises:
        DeviceNotFound: Nothing answers at `address`, or the chip is not an INA226.
        ValueError: `averaging` or `conversion_us` is not an allowed value.

    Attributes:
        address (int): 7-bit address.
        shunt_ohm (float): Shunt resistance (Ω).
        averaging (int): Samples averaged per reading.
        conversion_us (int): Conversion time per sample (µs).

    Example:
        ```python
        from pingoblin_battery import INA226, LinuxI2C

        ina = INA226(LinuxI2C(1), address=0x41)
        print(ina.bus_voltage(), ina.current())
        ```
    """

    def __init__(self, i2c, address=0x41, shunt_ohm=0.005, averaging=64, conversion_us=1100, configure=True):
        self.address = address
        self.shunt_ohm = shunt_ohm
        self.averaging = averaging
        self.conversion_us = conversion_us
        self._dev = I2CDevice(i2c, address, "INA226")
        try:
            mid = self._dev.u16be(REG_MANUFACTURER_ID)
            did = self._dev.u16be(REG_DIE_ID)
        except BusError:
            raise DeviceNotFound("INA226 not found at 0x%02X: check the pack's I2C header and "
                                 "its address switch" % address)
        if mid != MANUFACTURER_ID or did & 0xFFF0 != DIE_ID:
            raise DeviceNotFound("device at 0x%02X is not an INA226 (IDs 0x%04X, 0x%04X): another "
                                 "chip may share this address" % (address, mid, did))
        if configure:
            self.configure(averaging, conversion_us)

    @property
    def update_time_s(self):
        """Time for one fresh averaged reading of both channels (s).

        Example:
            ```python
            print(ina.update_time_s)                 # 0.14 s at 64 samples, 1.1 ms
            ```
        """
        return self.averaging * 2 * self.conversion_us / 1e6

    def configure(self, averaging=None, conversion_us=None):
        """Set continuous conversion, averaging and the calibration value.

        Args:
            averaging: Samples averaged per reading; `None` keeps the current value.
            conversion_us: Conversion time per sample (µs); `None` keeps the current value.

        Raises:
            ValueError: A value is not allowed.
            BusError: The chip did not answer.

        Example:
            ```python
            ina.configure(averaging=256)             # slower, quieter readings
            ```
        """
        avg = self.averaging if averaging is None else averaging
        ct = self.conversion_us if conversion_us is None else conversion_us
        if avg not in AVERAGING:
            raise ValueError("averaging must be one of %s, not %r" % (AVERAGING, avg))
        if ct not in CONVERSION_US:
            raise ValueError("conversion_us must be one of %s, not %r" % (CONVERSION_US, ct))
        c = CONVERSION_US.index(ct)
        self._dev.set_u16be(REG_CONFIG, (AVERAGING.index(avg) << 9) | (c << 6) | (c << 3) | 0x7)
        self._dev.set_u16be(REG_CALIBRATION, self.calibration_value())
        self.averaging = avg
        self.conversion_us = ct

    def calibration_value(self):
        """Calibration register value for the shunt, at 0.5 mA per current step.

        Returns:
            0.00512 / (0.5 mA × shunt), limited to 1–32767: 2048 for 5 mΩ.

        Example:
            ```python
            print(ina.calibration_value())
            ```
        """
        cal = int(0.00512 / (CURRENT_LSB * self.shunt_ohm) + 0.5)
        return 1 if cal < 1 else 0x7FFF if cal > 0x7FFF else cal

    def reset(self):
        """Reset every register to its power-on value (conversion stays on, no calibration).

        Example:
            ```python
            ina.reset()
            ina.configure()
            ```
        """
        self._dev.set_u16be(REG_CONFIG, 0x8000)

    def shunt_voltage(self):
        """Read the shunt voltage.

        Returns:
            Volts, positive when current flows from IN+ to IN−.

        Example:
            ```python
            print(ina.shunt_voltage() * 1000, "mV")
            ```
        """
        return self._dev.s16be(REG_SHUNT) * SHUNT_LSB

    def bus_voltage(self):
        """Read the bus voltage (IN− to GND on the packs).

        Returns:
            Volts, 0 to 40.96.

        Example:
            ```python
            print(ina.bus_voltage())
            ```
        """
        return self._dev.u16be(REG_BUS) * BUS_LSB

    def current(self):
        """Work out the current from the shunt voltage.

        Returns:
            Amps, positive when current flows from IN+ to IN−.

        Example:
            ```python
            print(ina.current())
            ```
        """
        return self.shunt_voltage() / self.shunt_ohm

    def power(self):
        """Read the chip's power register.

        Returns:
            Watts (bus voltage × current magnitude), from the calibration set by
            [`configure()`][pingoblin_battery.ina226.INA226.configure].

        Example:
            ```python
            print(ina.power())
            ```
        """
        current_lsb = 0.00512 / (self.calibration_value() * self.shunt_ohm)
        return self._dev.u16be(REG_POWER) * 25 * current_lsb

    def read(self):
        """Read the bus and shunt voltages.

        Returns:
            `(bus_volts, shunt_volts)`.

        Example:
            ```python
            v, vsh = ina.read()
            ```
        """
        return self.bus_voltage(), self.shunt_voltage()
