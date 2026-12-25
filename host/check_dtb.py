"""Validate the configured SPI CS0 wiring in a flattened device tree."""

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path


DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "configs" / "k1a.json"


class ContractError(ValueError):
    """The device tree does not satisfy the selected board rules."""


class InputError(ValueError):
    """The DTB, configuration, or host tool could not be read."""


@dataclass(frozen=True)
class Rules:
    spi_node: str
    spi_child: str
    gpio_controller: str
    cs_offset: int
    cs_flags: int
    legacy_led_node: str

    @classmethod
    def load(cls, path):
        rules = cls(**json.loads(path.read_text(encoding="utf-8")))
        paths = (rules.spi_node, rules.spi_child, rules.gpio_controller,
                 rules.legacy_led_node)
        for node in paths:
            if not isinstance(node, str) or not node.startswith("/"):
                raise InputError("DT node paths must be absolute")
            if any(part in ("", ".", "..") for part in node[1:].split("/")):
                raise InputError(f"invalid DT node path {node!r}")
        if rules.spi_child.rsplit("/", 1)[0] != rules.spi_node:
            raise InputError("spi_child must be directly under spi_node")
        for value in (rules.cs_offset, rules.cs_flags):
            if type(value) is not int or not 0 <= value <= 0xFFFFFFFF:
                raise InputError("cs_offset and cs_flags must be unsigned 32-bit cells")
        return rules


class DeviceTree:
    def __init__(self, path):
        self.path = path.resolve()
        self.properties = {}

    def read(self, *args):
        mode, *fields = args
        result = subprocess.run(
            ["fdtget", mode, str(self.path), *fields],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            timeout=10,
        )
        if result.returncode:
            raise InputError(result.stderr.strip() or f"fdtget exited {result.returncode}")
        return result.stdout.strip()

    def exists(self, node):
        parent = "/"
        for name in node[1:].split("/") if node != "/" else ():
            if name not in self.read("-l", parent).splitlines():
                return False
            parent = f"{parent.rstrip('/')}/{name}"
        return True

    def props(self, node):
        if node not in self.properties:
            self.properties[node] = set(self.read("-p", node).splitlines())
        return self.properties[node]

    def property(self, node, key, mode):
        if key not in self.props(node):
            raise ContractError(f"{node}: missing {key}")
        return self.read(mode, node, key)

    def cells(self, node, key):
        raw = self.property(node, key, "-tx")
        try:
            return [int(cell, 16) for cell in raw.split()]
        except ValueError as exc:
            raise InputError(f"{node} {key}: invalid cell output {raw!r}") from exc

    def disabled_ancestor(self, node):
        while True:
            if "status" in self.props(node):
                status = self.property(node, "status", "-ts")
                if status not in ("okay", "ok"):
                    return node, status
            if node == "/":
                return None
            node = node.rsplit("/", 1)[0] or "/"


def expect_cells(node, prop, actual, expected):
    if actual != expected:
        raise ContractError(f"{node} {prop}: expected {expected}, got {actual}")


def check(path, rules):
    tree = DeviceTree(path)
    for node in (rules.spi_node, rules.spi_child, rules.gpio_controller):
        if not tree.exists(node):
            raise ContractError(f"missing node {node}")
        disabled = tree.disabled_ancestor(node)
        if disabled:
            raise ContractError(f"{disabled[0]}: status={disabled[1]!r}")

    controller = rules.gpio_controller
    if "gpio-controller" not in tree.props(controller):
        raise ContractError(f"{controller}: missing gpio-controller")
    expect_cells(controller, "#gpio-cells", tree.cells(controller, "#gpio-cells"), [2])
    phandle_prop = "phandle" if "phandle" in tree.props(controller) else "linux,phandle"
    phandle = tree.cells(controller, phandle_prop)
    if len(phandle) != 1 or phandle[0] in (0, 0xFFFFFFFF):
        raise ContractError(f"{controller} {phandle_prop}: invalid phandle {phandle}")

    actual = tree.cells(rules.spi_node, "cs-gpios")[:3]
    expected = [phandle[0], rules.cs_offset, rules.cs_flags]
    expect_cells(rules.spi_node, "cs-gpios CS0", actual, expected)
    expect_cells(rules.spi_child, "reg", tree.cells(rules.spi_child, "reg"), [0])
    if not tree.property(rules.spi_child, "compatible", "-ts"):
        raise ContractError(f"{rules.spi_child}: empty compatible")

    led = rules.legacy_led_node
    if tree.exists(led) and tree.disabled_ancestor(led) is None:
        if tree.cells(led, "gpios")[:2] == expected[:2]:
            raise ContractError(f"{led}: enabled LED still uses CS0 GPIO")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dtb", type=Path, help="DTB file to check")
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    args = parser.parse_args()
    try:
        if not args.dtb.is_file():
            raise InputError(f"DTB file not found: {args.dtb}")
        check(args.dtb, Rules.load(args.config))
    except ContractError as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        return 1
    except (OSError, ValueError, TypeError, subprocess.TimeoutExpired) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    print("PASS: SPI CS0 DTB contract")
    return 0


if __name__ == "__main__":
    sys.exit(main())
