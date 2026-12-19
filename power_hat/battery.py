"""Battery state: state of charge, capacity and resistance.

The model now lives in the battery library: see
`pingoblin_battery.monitor`. This module re-exports it so
existing code keeps working.
"""

from pingoblin_battery.monitor import OCV_TABLE, soc_from_ocv, BatteryMonitor  # noqa: F401
