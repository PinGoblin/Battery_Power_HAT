from typing import Optional, Tuple

from .bus import I2CBus

REG_CONFIG: int
REG_SHUNT: int
REG_BUS: int
REG_POWER: int
REG_CURRENT: int
REG_CALIBRATION: int
REG_MANUFACTURER_ID: int
REG_DIE_ID: int
MANUFACTURER_ID: int
DIE_ID: int
SHUNT_LSB: float
BUS_LSB: float
CURRENT_LSB: float
AVERAGING: Tuple[int, ...]
CONVERSION_US: Tuple[int, ...]

class INA226:
    address: int
    shunt_ohm: float
    averaging: int
    conversion_us: int
    def __init__(
        self,
        i2c: I2CBus,
        address: int = 0x41,
        shunt_ohm: float = 0.005,
        averaging: int = 64,
        conversion_us: int = 1100,
        configure: bool = True,
    ) -> None: ...
    @property
    def update_time_s(self) -> float: ...
    def configure(self, averaging: Optional[int] = None, conversion_us: Optional[int] = None) -> None: ...
    def calibration_value(self) -> int: ...
    def reset(self) -> None: ...
    def shunt_voltage(self) -> float: ...
    def bus_voltage(self) -> float: ...
    def current(self) -> float: ...
    def power(self) -> float: ...
    def read(self) -> Tuple[float, float]: ...
