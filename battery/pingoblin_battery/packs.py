"""This module describes the PinGoblin Battery Pack DUAL and QUAD.

The figures are the packs' published specifications. Other code reads them from here
instead of keeping its own copies.
"""


class PackSpec:
    """Ratings of one pack model.

    Args:
        name: Model name.
        series: Cells in series.
        parallel: Cells in parallel.
        max_charge_current: Highest recommended charge current (A).
        continuous_current: Highest continuous discharge current (A).
        cutoff_high: Cell over-charge cut-off (V).
        cutoff_low: Cell over-discharge cut-off (V).
        balance_voltage: Cell voltage above which balancing runs (V).
        temperature_cutoff: Typical temperature cut-off (°C).

    Attributes:
        name (str): Model name.
        series (int): Cells in series.
        parallel (int): Cells in parallel.
        max_charge_current (float): Highest recommended charge current (A).
        continuous_current (float): Highest continuous discharge current (A).
        cutoff_high (float): Cell over-charge cut-off (V).
        cutoff_low (float): Cell over-discharge cut-off (V).
        balance_voltage (float): Cell voltage above which balancing runs (V).
        temperature_cutoff (float): Typical temperature cut-off (°C).

    Example:
        ```python
        from pingoblin_battery import QUAD

        print(QUAD.cells, QUAD.voltage_range, QUAD.max_charge_current)
        ```
    """

    def __init__(self, name, series, parallel, max_charge_current, continuous_current=5.0,
                 cutoff_high=4.25, cutoff_low=2.80, balance_voltage=4.20, temperature_cutoff=60.4):
        self.name = name
        self.series = series
        self.parallel = parallel
        self.max_charge_current = max_charge_current
        self.continuous_current = continuous_current
        self.cutoff_high = cutoff_high
        self.cutoff_low = cutoff_low
        self.balance_voltage = balance_voltage
        self.temperature_cutoff = temperature_cutoff

    @property
    def cells(self):
        """Number of cells fitted.

        Example:
            ```python
            print(DUAL.cells)                        # 2
            ```
        """
        return self.series * self.parallel

    @property
    def voltage_range(self):
        """Pack voltage between the over-discharge and over-charge cut-offs (V).

        Returns:
            `(low, high)`: 5.6 and 8.5 V for a 2S pack.

        Example:
            ```python
            low, high = DUAL.voltage_range
            ```
        """
        return (self.cutoff_low * self.series, self.cutoff_high * self.series)

    def __repr__(self):
        return "PackSpec(%s, %dS%dP)" % (self.name, self.series, self.parallel)


DUAL = PackSpec("PinGoblin Battery Pack DUAL", 2, 1, max_charge_current=2.0)
"""PinGoblin Battery Pack DUAL: two 18650 cells, 2S1P. Charge at 2 A or less."""

QUAD = PackSpec("PinGoblin Battery Pack QUAD", 2, 2, max_charge_current=4.0)
"""PinGoblin Battery Pack QUAD: four 18650 cells, 2S2P. Charge at 4 A or less."""

PACKS = {"dual": DUAL, "quad": QUAD}
"""Pack models by short name: `"dual"` and `"quad"`."""


def pack_spec(name_or_spec):
    """Look up a pack model.

    Args:
        name_or_spec: `"dual"`, `"quad"` (any case) or a [`PackSpec`][pingoblin_battery.packs.PackSpec].

    Returns:
        The [`PackSpec`][pingoblin_battery.packs.PackSpec].

    Raises:
        ValueError: The name is not a known pack.

    Example:
        ```python
        from pingoblin_battery import pack_spec

        print(pack_spec("quad").parallel)        # 2
        ```
    """
    if isinstance(name_or_spec, PackSpec):
        return name_or_spec
    spec = PACKS.get(str(name_or_spec).lower())
    if spec is None:
        raise ValueError("unknown pack %r: use 'dual' or 'quad'" % (name_or_spec,))
    return spec
