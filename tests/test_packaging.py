"""The packaging files and the bits of the application they rely on."""

from __future__ import annotations

import tomllib
from pathlib import Path

import pytest
from PySide6.QtWidgets import QApplication

import easydbms
from easydbms.app import main
from easydbms.ui.icons import app_icon, draw_app_icon

ROOT = Path(easydbms.__file__).resolve().parent.parent


def test_version_flag_prints_the_version_without_starting_the_gui(
    capsys: pytest.CaptureFixture[str],
) -> None:
    assert main(["easydbms", "--version"]) == 0
    assert capsys.readouterr().out.strip() == f"EasyDBMS {easydbms.__version__}"


def test_the_version_in_pyproject_and_in_the_package_agree() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    assert project["version"] == easydbms.__version__


def test_the_optional_cloud_sdks_are_extras_not_requirements() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
    required = " ".join(project["dependencies"])
    for sdk in ("boto3", "azure-identity", "google-auth"):
        assert sdk not in required
    extras = project["optional-dependencies"]
    assert {"aws", "azure", "gcp", "cloud", "build"} <= set(extras)
    assert any("boto3" in d for d in extras["cloud"])
    assert any("pyinstaller" in d.lower() for d in extras["build"])


def test_the_pyinstaller_spec_and_scripts_are_valid_python() -> None:
    for name in (
        "packaging/easydbms.spec",
        "packaging/launcher.py",
        "scripts/build_app.py",
        "scripts/build_msi.py",
        "scripts/build_windows_installer.py",
        "scripts/make_icon.py",
    ):
        compile((ROOT / name).read_text(encoding="utf-8"), name, "exec")


def test_the_launcher_starts_the_real_entry_point() -> None:
    text = (ROOT / "packaging" / "launcher.py").read_text(encoding="utf-8")
    assert "from easydbms.app import main" in text


def test_the_windows_tasks_require_python_312() -> None:
    setup = (ROOT / "scripts" / "setup_windows_installer_build.ps1").read_text(encoding="utf-8")
    wrapper = (ROOT / "scripts" / "build_windows_installer.py").read_text(encoding="utf-8")
    assert "-3.12" in setup
    assert "Python.Python.3.12" in setup
    assert "resolve_python312" in wrapper


def test_the_installer_localizations_are_english_and_ukrainian_only() -> None:
    en = (ROOT / "packaging" / "easydbms-en-US.wxl").read_text(encoding="utf-8")
    uk = (ROOT / "packaging" / "easydbms-uk-UA.wxl").read_text(encoding="utf-8")
    assert 'Culture="en-US"' in en
    assert 'Culture="uk-UA"' in uk
    assert not set("ыэъЫЭЪёЁ") & set(uk)


def test_the_workflows_are_valid_yaml_with_the_expected_jobs() -> None:
    yaml = pytest.importorskip("yaml")
    ci = yaml.safe_load((ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
    assert "test" in ci["jobs"]
    steps = " ".join(str(s.get("run", "")) for s in ci["jobs"]["test"]["steps"])
    assert "ruff check" in steps
    assert "mypy" in steps
    assert "pytest" in steps
    build = yaml.safe_load(
        (ROOT / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8")
    )
    assert build["jobs"]["build"]["strategy"]["matrix"]["os"] == [
        "ubuntu-latest",
        "windows-latest",
        "macos-latest",
    ]


def test_the_painted_icon_is_not_blank(qapp: QApplication) -> None:
    pixmap = draw_app_icon(128)
    assert (pixmap.width(), pixmap.height()) == (128, 128)
    image = pixmap.toImage()
    colors = {image.pixel(x, y) for x in range(0, 128, 8) for y in range(0, 128, 8)}
    assert len(colors) >= 4  # transparent corners, the tile, the cards
    assert image.pixelColor(0, 0).alpha() == 0
    assert not app_icon().isNull()
    assert app_icon().pixmap(32, 32).width() == 32


def test_the_shipped_icon_files_exist() -> None:
    assert (ROOT / "packaging" / "icon.png").stat().st_size > 1000
    assert (ROOT / "packaging" / "icon.ico").stat().st_size > 1000
