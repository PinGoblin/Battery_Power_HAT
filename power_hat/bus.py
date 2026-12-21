"""I²C access and the library's exception classes.

These now live in the battery library: see `pingoblin_battery.bus`.
This module re-exports them so existing code keeps working, and `power_hat` raises the
same classes, so `except power_hat.PowerError` also catches errors from `pingoblin_battery`.
"""

from pingoblin_battery.bus import (PowerError, DeviceNotFound, BusError, NotSupported,  # noqa: F401
                                   LinuxI2C, open_bus, I2CDevice)
