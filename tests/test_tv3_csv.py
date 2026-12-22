"""Chạy từ gốc project: python tests/test_tv3_csv.py build/run_all.exe build/aggregate.exe data_test"""
import csv
from pathlib import Path
import subprocess
import sys
import tempfile


def run(*args, fails=False):
    result = subprocess.run(args, capture_output=True)
    assert (result.returncode != 0) == fails, result.stderr
    return result.stderr


def records(path):
    with path.open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def test(runner, aggregate, data, folder):
    dest = folder / "demo"
    run(runner, data, dest, "1000")
    raw = dest / "raw_ALL.csv"
    summary = dest / "summary.csv"
    rows = records(raw)
    assert len(rows) == 160 and all(row["ok"] == "1" for row in rows)
    assert not run(aggregate, summary, raw)
    groups = records(summary)
    assert len(groups) == 32 and all(row["reps"] == "5" for row in groups)
    assert b"Da co ket qua" in run(runner, data, dest, "1000", fails=True)
    partial = folder / "unfinished.partial"
    partial.mkdir()
    marker = partial / "keep"
    marker.write_bytes(b"keep")
    assert b"unfinished.partial" in run(runner, data, folder / "unfinished", "1000", fails=True)
    assert marker.read_bytes() == b"keep"
    lines = raw.read_text().splitlines()
    sample = folder / "sample.csv"
    for count in range(1, 6):
        old = [line.rsplit(",", 1)[0] + ",true" for line in lines[1:count+1]]
        sample.write_text("\n".join([lines[0]] + old) + "\n")
        warning = run(aggregate, summary, sample)
        if count < 5:
            missing = " ".join(map(str, range(count, 5)))
            assert ("thieu rep: " + missing).encode() in warning
        else:
            assert not warning
        assert (records(summary)[0]["time_ms_std"] == "") == (count == 1)
    assert b"Trung" in run(aggregate, summary, sample, sample, fails=True)
    sample.write_text(lines[0] + "\n" + lines[1].replace(",1000,0,", ",1000,5,") + "\n")
    assert b"0..4" in run(aggregate, summary, sample, fails=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        test(*[Path(arg).resolve() for arg in sys.argv[1:]], Path(folder))
    print("PASS 160 rows, 32 groups, rep, ok, partial")
