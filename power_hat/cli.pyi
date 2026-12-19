from typing import List, Optional

from .board import Power

DEFAULT_STATE: str
SETTINGS: str
UNIT: str
HOOK: str
RUN_DIR: str
LOWBATT_FLAG: str

def _hat(args: List[str]) -> Power: ...
def main(argv: Optional[List[str]] = None) -> int: ...
