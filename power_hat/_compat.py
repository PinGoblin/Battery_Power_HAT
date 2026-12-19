"""Portability layer: kept so existing imports keep working.

Internal module: not part of the public interface. It now lives in `pingoblin_battery._compat`.
"""

from pingoblin_battery._compat import (MICROPYTHON, const, ticks_ms, ticks_diff, sleep_ms,  # noqa: F401
                                       now_s, wall_time, to_signed16, clamp)
