"""Команды варианта №3 через настоящий процесс Python."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
CLEAN = [12.5, 15.3, 14.8, 13.9, 14.2, 15.1, 13.5]


def run_example(tmp_path, options):
    folder = tmp_path / "data"
    folder.mkdir()
    (folder / "values.txt").write_bytes(
        (ROOT / "data/values.txt").read_bytes()
    )
    cmd = [
        sys.executable,
        str(ROOT / "main.py"),
        "-i",
        "data/values.txt",
        "--mode",
    ]
    result = subprocess.run(
        cmd + options.split(), cwd=tmp_path, capture_output=True, check=True
    )
    return json.loads(result.stdout)


def test_process(tmp_path):
    assert (
        run_example(tmp_path, "process --min-value 10 --max-value 20") == CLEAN
    )


def test_analyze(tmp_path):
    result = run_example(tmp_path, "analyze --outlier-threshold 50")
    assert result["values"] == CLEAN
    assert result["median"] == 14.2
    assert result["mean"] == pytest.approx(99.3 / 7)
    assert result["variance"] == pytest.approx(4094 / 4900)
    assert result["range"] == pytest.approx(2.8)


def test_stats(tmp_path):
    result = run_example(tmp_path, "stats")
    assert result["count"] == 8 and result["maximum"] == 100
    assert result["mean"] == pytest.approx(199.3 / 8)
