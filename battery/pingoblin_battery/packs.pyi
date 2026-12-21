from typing import Dict, Tuple, Union

class PackSpec:
    name: str
    series: int
    parallel: int
    max_charge_current: float
    continuous_current: float
    cutoff_high: float
    cutoff_low: float
    balance_voltage: float
    temperature_cutoff: float
    def __init__(
        self,
        name: str,
        series: int,
        parallel: int,
        max_charge_current: float,
        continuous_current: float = 5.0,
        cutoff_high: float = 4.25,
        cutoff_low: float = 2.80,
        balance_voltage: float = 4.20,
        temperature_cutoff: float = 60.4,
    ) -> None: ...
    @property
    def cells(self) -> int: ...
    @property
    def voltage_range(self) -> Tuple[float, float]: ...

DUAL: PackSpec
QUAD: PackSpec
PACKS: Dict[str, PackSpec]

def pack_spec(name_or_spec: Union[str, PackSpec]) -> PackSpec: ...
