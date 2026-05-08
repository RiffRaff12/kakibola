import shutil
from pathlib import Path


def archive(session_n: int, group_dir: Path, action_dir: Path, archive_dir: Path) -> None:
    dest = archive_dir / f"session-{session_n}"
    for src, name in ((group_dir, "group"), (action_dir, "action")):
        target = dest / name
        target.mkdir(parents=True, exist_ok=True)
        for file in src.iterdir():
            shutil.move(str(file), target / file.name)
