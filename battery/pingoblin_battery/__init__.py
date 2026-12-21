"""PinGoblin Battery Pack DUAL and QUAD: Python and MicroPython library.

Reads a pack's I²C monitor (pack Ver 1.3 and later) and models its state of charge. The
same library supplies the battery model and I²C layer used by the PinGoblin 2S Battery
Power HAT+ library, `power_hat`.

Example: Raspberry Pi
    ```python
    from pingoblin_battery import Pack

    pack = Pack(pack="dual", cell_capacity_mah=3000)
    print(pack.poll())
    ```

Example: MicroPython
    ```python
    from machine import I2C, Pin
    from pingoblin_battery import Pack

    pack = Pack(I2C(0, sda=Pin(4), scl=Pin(5), freq=400000), address=0x41, pack="quad")
    s = pack.poll()
    print(s.voltage, s.current, s.soc)
    ```
"""

from .bus import (PowerError, DeviceNotFound, BusError, NotSupported, LinuxI2C,
                  I2CDevice, open_bus)
from .monitor import BatteryMonitor, soc_from_ocv, OCV_TABLE
from .packs import PackSpec, DUAL, QUAD, PACKS, pack_spec
from .ina226 import INA226
from .pack import Pack, PackStatus, find_packs, ADDRESSES, DEFAULT_ADDRESS

__version__ = "1.0.0"
