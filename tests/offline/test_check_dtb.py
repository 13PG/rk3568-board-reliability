import shutil
import subprocess
import sys
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
SPI = "/spi@fe640000"
CHILD = f"{SPI}/spi_test@0"
GPIO = "/pinctrl/gpio3@fe760000"
LED = "/leds/gpio3b5"


def cells(node, key, *values):
    return ["-tx", node, key, *values]


def status(node, value):
    return ["-ts", node, "status", value]


@pytest.fixture(scope="session")
def compiled_dtb(tmp_path_factory):
    for tool in ("dtc", "fdtget", "fdtput"):
        if shutil.which(tool) is None:
            pytest.fail(f"{tool} missing. Install device-tree-compiler.")
    dtb = tmp_path_factory.mktemp("dtb") / "original.dtb"
    subprocess.run(
        ["dtc", "-I", "dts", "-O", "dtb", "-o", str(dtb),
         str(ROOT / "tests" / "fixtures" / "k1a-spi.dts")],
        check=True,
    )
    return dtb


def check(dtb):
    return subprocess.run(
        [sys.executable, str(ROOT / "host" / "check_dtb.py"), str(dtb)],
        capture_output=True, text=True, timeout=30,
    )


@pytest.mark.parametrize(("edits", "diagnostic"), [
    pytest.param([], "", id="correct"),
    pytest.param([["-d", SPI, "cs-gpios"]], "missing cs-gpios", id="missing-cs"),
    pytest.param([cells(SPI, "cs-gpios", "33", "c", "1")], "cs-gpios CS0", id="wrong-pin"),
    pytest.param([cells(SPI, "cs-gpios", "33", "d", "0")], "cs-gpios CS0", id="wrong-polarity"),
    pytest.param([cells(SPI, "cs-gpios", "22", "d", "1")], "cs-gpios CS0", id="wrong-bank"),
    pytest.param([
        cells(GPIO, "phandle", "78"),
        cells(SPI, "cs-gpios", "78", "d", "1"),
        cells(LED, "gpios", "78", "d", "0"),
    ], "", id="consistent-renumbering"),
    pytest.param([cells(CHILD, "reg", "1")], "reg: expected [0]", id="wrong-child"),
    pytest.param([["-d", CHILD, "compatible"]], "missing compatible", id="missing-compatible"),
    pytest.param([status(SPI, "disabled")], f"{SPI}: status=", id="disabled-controller"),
    pytest.param([status(CHILD, "disabled")], f"{CHILD}: status=", id="disabled-child"),
    pytest.param([status("/pinctrl", "disabled")], "/pinctrl: status=", id="disabled-ancestor"),
    pytest.param([cells(GPIO, "#gpio-cells", "3")], "#gpio-cells", id="wrong-gpio-cells"),
    pytest.param([status(LED, "okay")], "LED still uses CS0", id="led-conflict"),
    pytest.param([["-r", "/leds"]], "", id="led-removed"),
])
def test_spi_contract(compiled_dtb, tmp_path, edits, diagnostic):
    fixture = tmp_path / "test.dtb"
    shutil.copyfile(compiled_dtb, fixture)
    for mode, *arguments in edits:
        subprocess.run(["fdtput", mode, str(fixture), *arguments], check=True)

    result = check(fixture)
    if diagnostic:
        assert result.returncode == 1, result.stderr
        assert diagnostic in result.stderr
    else:
        assert result.returncode == 0, result.stderr
        assert "PASS" in result.stdout


def test_bad_input(tmp_path):
    malformed = tmp_path / "malformed.dtb"
    malformed.write_bytes(b"not a device tree")
    result = check(malformed)
    assert result.returncode == 2
    assert "ERROR" in result.stderr
