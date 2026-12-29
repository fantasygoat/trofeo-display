#!/usr/bin/env python3
"""Build and run the firmware's host unit tests with the system C compiler."""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

FW = Path(__file__).resolve().parents[1]


def main() -> int:
    cc = shutil.which("cc") or shutil.which("clang") or shutil.which("gcc")
    if not cc:
        print("No host C compiler found", file=sys.stderr)
        return 2
    rc = 0
    with tempfile.TemporaryDirectory() as tmp:
        # run once with the custom sticky-image policy (default) and once with upstream behaviour
        for mode in (1, 0):
            exe = Path(tmp) / f"test_boot_settings_{mode}"
            cmd = [
                cc, "-std=c11", "-O1", "-g", "-Wall", "-Wextra", "-Werror", "-DTDOF_HOST_TEST",
                f"-DTDOF_TRUSTED_NEVER_STOCK={mode}",
                "-fsanitize=undefined", f"-I{FW / 'include'}",
                str(FW / "tests" / "test_boot_settings.c"),
                str(FW / "src" / "boot_ab.c"),
                str(FW / "src" / "settings.c"),
                "-o", str(exe),
            ]
            subprocess.run(cmd, check=True)
            print(f"== TDOF_TRUSTED_NEVER_STOCK={mode}")
            rc |= subprocess.run([str(exe)]).returncode
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
