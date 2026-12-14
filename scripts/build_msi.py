"""Build the EasyDBMS Windows MSI installer from a PyInstaller output folder."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_wix_tool(name: str) -> str:
    found = shutil.which(name)
    if found:
        return found

    candidates = [
        Path(os.environ.get("WIX", "")) / "bin" / f"{name}.exe",
        Path(r"C:\Program Files (x86)\WiX Toolset v3.14\bin") / f"{name}.exe",
        Path(r"C:\Program Files (x86)\WiX Toolset v3.11\bin") / f"{name}.exe",
        Path(r"C:\Program Files\WiX Toolset v3.14\bin") / f"{name}.exe",
        Path(r"C:\Program Files\WiX Toolset v3.11\bin") / f"{name}.exe",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return str(candidate)
    raise FileNotFoundError(
        f"{name}.exe was not found. Install WiX Toolset 3.14 (for example: choco install wixtoolset)."
    )


def run(command: list[str]) -> None:
    print("+", " ".join(command), flush=True)
    subprocess.run(command, cwd=ROOT, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--app-dir",
        type=Path,
        default=ROOT / "dist" / "EasyDBMS",
        help="PyInstaller one-folder output",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=ROOT / "dist",
        help="Directory for localized MSI files",
    )
    args = parser.parse_args()

    if sys.platform != "win32":
        print("MSI installers must be built on Windows.", file=sys.stderr)
        return 2

    app_dir = args.app_dir.resolve()
    output_dir = args.output_dir.resolve()
    if not app_dir.is_dir():
        print(f"application folder not found: {app_dir}", file=sys.stderr)
        return 1

    output_dir.mkdir(parents=True, exist_ok=True)
    work_dir = ROOT / "build" / "msi"
    work_dir.mkdir(parents=True, exist_ok=True)
    harvest = work_dir / "easydbms-files.wxs"

    heat = find_wix_tool("heat")
    candle = find_wix_tool("candle")
    light = find_wix_tool("light")

    run([
        heat,
        "dir",
        str(app_dir),
        "-cg",
        "AppFiles",
        "-dr",
        "INSTALLFOLDER",
        "-srd",
        "-sreg",
        "-ag",
        "-sfrag",
        "-var",
        "var.SourceDir",
        "-out",
        str(harvest),
    ])
    outputs: list[Path] = []
    for culture, locale in (("en-US", "1033"), ("uk-UA", "1058")):
        localization = ROOT / "packaging" / f"easydbms-{culture}.wxl"
        culture_dir = work_dir / culture
        culture_dir.mkdir(parents=True, exist_ok=True)
        run([
            candle,
            "-nologo",
            "-arch",
            "x64",
            "-ext",
            "WixUIExtension",
            "-dSourceDir=" + str(app_dir),
            "-dProductLanguage=" + locale,
            "-loc",
            str(localization),
            str(ROOT / "packaging" / "easydbms.wxs"),
            str(harvest),
            "-out",
            str(culture_dir) + "\\",
        ])
        output = output_dir / f"EasyDBMS-0.7.0-{culture}.msi"
        run([
            light,
            "-nologo",
            "-sval",
            "-ext",
            "WixUIExtension",
            "-loc",
            str(localization),
            str(culture_dir / "easydbms.wixobj"),
            str(culture_dir / "easydbms-files.wixobj"),
            "-out",
            str(output),
        ])
        if not output.is_file():
            print(f"MSI was not produced: {output}", file=sys.stderr)
            return 1
        outputs.append(output)

    for output in outputs:
        print(f"built {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
