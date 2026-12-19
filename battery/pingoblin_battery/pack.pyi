from typing import Any, Dict, Iterable, List, Optional, Tuple, Union

from .bus import I2CBus
from .ina226 import INA226
from .monitor import BatteryMonitor
from .packs import PackSpec

DEFAULT_ADDRESS: int
ADDRESSES: Tuple[int, ...]

def find_packs(i2c: I2CBus, addresses: Iterable[int] = ...) -> List[int]: ...

class PackStatus:
    time: Optional[float]
    ok: bool
    address: int
    voltage: Optional[float]
    cell_voltage: Optional[float]
    current: Optional[float]
    power: Optional[float]
    charging: bool
    discharging: bool
    soc: Optional[float]
    remaining_mah: Optional[float]
    capacity_mah: Optional[float]
    time_to_empty_h: Optional[float]
    time_to_full_h: Optional[float]
    resistance: Optional[float]
    low: bool
    should_shutdown: bool
    def __init__(self, t: Optional[float] = None, address: int = ...) -> None: ...
    def to_dict(self) -> Dict[str, Any]: ...

class Pack:
    FULL_MARGIN: float
    TAPER_C: float
    spec: PackSpec
    i2c: I2CBus
    address: int
    shunt_ohm: float
    averaging: int
    low_battery_soc: float
    low_battery_voltage: float
    state_file: Optional[str]
    battery: BatteryMonitor
    ina: Optional[INA226]
    def __init__(
        self,
        i2c: Optional[I2CBus] = None,
        address: int = ...,
        pack: Union[str, PackSpec] = "dual",
        cell_capacity_mah: float = 3000.0,
        full_cell_voltage: float = 4.10,
        shunt_ohm: float = 0.005,
        averaging: int = 64,
        low_battery_soc: float = 5.0,
        low_battery_voltage: float = 6.2,
        state_file: Optional[str] = None,
        required: bool = True,
        bus: int = 1,
    ) -> None: ...
    def _connect(self) -> None: ...
    def read(self) -> Tuple[float, float]: ...
    def poll(self) -> PackStatus: ...
    def new_cells_fitted(self) -> None: ...
    def _load_state(self) -> None: ...
    def save_state(self) -> None: ...
