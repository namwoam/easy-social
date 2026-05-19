from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "easy_social" / "static"
DEST = ROOT / "public" / "static"
SKIP_NAMES = {"uploads"}


def main() -> None:
    if DEST.exists():
        shutil.rmtree(DEST)
    DEST.parent.mkdir(parents=True, exist_ok=True)

    for path in SOURCE.rglob("*"):
        if not path.is_file():
            continue
        relative = path.relative_to(SOURCE)
        if relative.parts and relative.parts[0] in SKIP_NAMES:
            continue
        target = DEST / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)

    print(f"Synced static assets to {DEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
