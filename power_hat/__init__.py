"""2S Battery Power HAT+ for Raspberry Pi: Python and MicroPython library.

The package re-exports everything most programs need, so `from power_hat import Power`
is enough for normal use. The battery model, the I²C layer and the exception classes come
from the battery library, `pingoblin_battery`, which is installed with this one.

Example: Raspberry Pi
    ```python
    from power_hat import Power

    hat = Power(cells_parallel=1, cell_capacity_mah=3000)
    print(hat.report())
    ```

Example: MicroPython
    ```python
    from machine import I2C, Pin
    from power_hat import Power

    hat = Power(I2C(0, sda=Pin(4), scl=Pin(5), freq=400000), pi_monitor=False)
    s = hat.poll()
    print(s.vbat, s.soc, s.fault_codes())
    ```
"""

from .board import Power, Snapshot, FACTORY_PDOS
from .bq25798 import BQ25798, ADCReading
from .stusb4500 import STUSB4500, PDO, Contract
from pingoblin_battery.monitor import BatteryMonitor
from .faults import Fault, CATALOGUE, INFO, WARNING, CRITICAL
from pingoblin_battery.bus import (PowerError, DeviceNotFound, BusError, NotSupported, LinuxI2C,
                                   I2CDevice, open_bus)

__version__ = "2.1.0"
