"""Build the EasyDBMS app and localized Windows MSI packages for VS Code."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(command: list[str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> int:
    if sys.platform != "win32":
        print("This build must run on Windows.", file=sys.stderr)
        return 2

    run([sys.executable, "-m", "pip", "install", "-e", ".[gui,cloud,build]"])
    run([sys.executable, str(ROOT / "scripts" / "build_app.py"), "--check"])
    run([sys.executable, str(ROOT / "scripts" / "build_msi.py")])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
