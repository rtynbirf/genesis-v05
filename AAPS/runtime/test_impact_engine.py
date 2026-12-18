#!/usr/bin/env python3
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def test_i74_propagates():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "impact_engine.py"), "I74"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "C16" in proc.stdout
    assert "C17" in proc.stdout
    assert "F28" in proc.stdout


def test_c12_propagates():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "impact_engine.py"), "C12"],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "C14" in proc.stdout
    assert "F28" in proc.stdout


if __name__ == "__main__":
    test_i74_propagates()
    test_c12_propagates()
    print("PASS impact_engine tests")
