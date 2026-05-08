import json
from pathlib import Path

_DEFAULT = 42


def get_current(path: Path) -> int:
    if not path.exists():
        return _DEFAULT
    return json.loads(path.read_text())["current"]


def increment(path: Path) -> None:
    current = get_current(path)
    path.write_text(json.dumps({"current": current + 1}))
