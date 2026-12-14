"""Build the EasyDBMS app and localized Windows MSI packages for VS Code."""

from __future__ import annotations

import subprocess
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(command: list[str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def resolve_python312() -> list[str] | None:
    if sys.platform == "win32" and sys.version_info[:2] == (3, 12):
        return [sys.executable]

    py_launcher = shutil.which("py")
    if py_launcher:
        probe = subprocess.run(
            [py_launcher, "-3.12", "-c", "import sys; print(sys.executable)"],
            capture_output=True,
            text=True,
        )
        if probe.returncode == 0:
            return [py_launcher, "-3.12"]

    python312 = shutil.which("python3.12")
    if python312:
        return [python312]
    return None


def main() -> int:
    if sys.platform != "win32":
        print("This build must run on Windows.", file=sys.stderr)
        return 2

    python312 = resolve_python312()
    if python312 is None:
        print(
            "Python 3.12 is required. Run the setup task or install it with "
            "'winget install --exact --id Python.Python.3.12'.",
            file=sys.stderr,
        )
        return 1

    run([*python312, "-m", "pip", "install", "-e", ".[gui,cloud,build]"])
    run([*python312, str(ROOT / "scripts" / "build_app.py"), "--check"])
    run([*python312, str(ROOT / "scripts" / "build_msi.py")])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
