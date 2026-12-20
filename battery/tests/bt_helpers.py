"""Shared set-up for the pingoblin_battery test suite (CPython only).

Puts the package on the import path so the tests run from a checkout without installing.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)            # the battery/ folder: the library's own project root
for p in (ROOT, HERE):
    if p not in sys.path:
        sys.path.insert(0, p)


class FakeClock:
    """Monotonic clock under test control."""

    def __init__(self, t=1000.0):
        self.t = float(t)

    def __call__(self):
        return self.t

    def advance(self, seconds):
        self.t += seconds
