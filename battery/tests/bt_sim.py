"""Register-level simulators for testing pingoblin_battery without hardware.

Runs on CPython and MicroPython. `FakeINA226` behaves like the pack's INA226 behind its
5 mΩ shunt; `FakeBus` routes `machine.I2C`-style calls to fake chips by address.
"""

EIO = 5
ENODEV = 19


class MemoryBus:
    """machine.I2C-style bus backed by a 256-byte register file per address."""

    def __init__(self, addresses=(0x50,)):
        self.mem = {a: bytearray(256) for a in addresses}
        self.writes = []
        self.fail_reads = False
        self.fail_writes = False

    def readfrom_mem(self, addr, reg, n):
        if self.fail_reads or addr not in self.mem:
            raise OSError(EIO, "EIO")
        return bytes(self.mem[addr][reg:reg + n])

    def writeto_mem(self, addr, reg, buf):
        if self.fail_writes or addr not in self.mem:
            raise OSError(EIO, "EIO")
        self.writes.append((addr, reg, bytes(buf)))
        self.mem[addr][reg:reg + len(buf)] = buf


class FakeINA226:
    """INA226 with 16-bit big-endian registers, as fitted to the packs (IN+ on the cell side)."""

    DEFAULTS = {0x00: 0x4127, 0x01: 0, 0x02: 0, 0x03: 0, 0x04: 0, 0x05: 0, 0x06: 0, 0x07: 0,
                0xFE: 0x5449, 0xFF: 0x2260}

    def __init__(self, shunt_ohm=0.005):
        self.shunt_ohm = shunt_ohm
        self.r = dict(self.DEFAULTS)
        self.writes = []
        self.fail = False
        self.set_pack(7.6, 0.0)

    def set_pack(self, volts, amps):
        """Set the cell voltage (V) and the pack current (A, positive = charging)."""
        vsh = -amps * self.shunt_ohm                     # discharge flows IN+ -> IN-
        raw = int(round(vsh / 2.5e-6))
        raw = max(-32768, min(32767, raw))
        self.r[0x01] = raw & 0xFFFF
        self.r[0x02] = int(round((volts - vsh) / 1.25e-3)) & 0x7FFF
        self._derived()

    def _derived(self):
        sh = self.r[0x01] - 0x10000 if self.r[0x01] & 0x8000 else self.r[0x01]
        cal = self.r[0x05]
        cur = int(sh * cal / 2048)
        self.r[0x04] = cur & 0xFFFF
        self.r[0x03] = int(abs(cur) * self.r[0x02] / 20000) & 0xFFFF

    def read(self, reg, n):
        if self.fail:
            raise OSError(EIO, "EIO")
        out = bytearray()
        while len(out) < n:
            v = self.r.get(reg, 0)
            out.append((v >> 8) & 0xFF)
            out.append(v & 0xFF)
            reg += 1
        return bytes(out[:n])

    def write(self, reg, buf):
        if self.fail:
            raise OSError(EIO, "EIO")
        self.writes.append((reg, bytes(buf)))
        v = (buf[0] << 8) | buf[1]
        if reg == 0x00 and v & 0x8000:
            keep = (self.r[0x01], self.r[0x02])
            self.r = dict(self.DEFAULTS)
            self.r[0x01], self.r[0x02] = keep
        elif reg in (0x00, 0x05, 0x06, 0x07):
            self.r[reg] = v
        self._derived()


class FakeOther:
    """A different chip at a pack address (an SHT3x humidity sensor at 0x44, say)."""

    def read(self, reg, n):
        return bytes(n)

    def write(self, reg, buf):
        pass


class FakeBus:
    """machine.I2C-like bus holding fake chips by address."""

    def __init__(self, devices=None):
        self.devices = {0x41: FakeINA226()} if devices is None else dict(devices)

    @property
    def ina(self):
        return self.devices.get(0x41)

    def readfrom_mem(self, addr, reg, n):
        d = self.devices.get(addr)
        if d is None:
            raise OSError(ENODEV, "ENODEV")
        return d.read(reg, n)

    def writeto_mem(self, addr, reg, buf):
        d = self.devices.get(addr)
        if d is None:
            raise OSError(ENODEV, "ENODEV")
        d.write(reg, buf)

    def scan(self):
        return sorted(self.devices)
