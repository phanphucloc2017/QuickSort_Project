"""TV2 - Vẽ 12 biểu đồ cụm 2 (QS2, QS3, QS6) từ results/summary_TV2.csv.

Chạy tại thư mục gốc repo:  python tools/plot_cum2.py
Tùy chọn:                    python tools/plot_cum2.py <summary.csv> <thư_mục_ảnh>
Kết quả: figs/fig_<time|cmp|assign>_<random|sorted|reversed|dup>_cum2.png

Quy chuẩn (STANDARDS.md mục 7): trục log-log, điểm = trung bình 5 lần, thanh sai số = ±1 độ lệch
chuẩn mẫu, nét đứt = c·f(n) với c là trung bình nhân của y/f(n) ở 4 cỡ lớn nhất.
f(n) = n·log2(n); riêng QS2, QS3 trên dup dùng n² (Lomuto suy biến khi có khóa trùng).
Màu cố định: QS2 #FF7F0E, QS3 #2CA02C, QS6 #8C564B.
Cần: Python 3, matplotlib (pip install matplotlib).
Mã được soạn với sự hỗ trợ của Claude (Anthropic); ghi nguồn trong TLTK.
"""
import csv
import math
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.ticker import FixedLocator, NullFormatter  # noqa: E402

SUMMARY = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("results/summary_TV2.csv")
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("figs")

ALGOS = ["QS2", "QS3", "QS6"]
COLORS = {"QS2": "#FF7F0E", "QS3": "#2CA02C", "QS6": "#8C564B"}
MARKERS = {"QS2": "s", "QS3": "^", "QS6": "X"}
TYPES = ["random", "sorted", "reversed", "dup"]
METRICS = [("time", "time_ms", "Thời gian chạy (ms)"), ("cmp", "cmp", "Số phép so sánh"), ("assign", "assign", "Số phép gán")]
SIZES = [1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000]


def model(algo, dtype):
    """Mô hình tham chiếu f(n) và nhãn hiển thị."""
    if algo in ("QS2", "QS3") and dtype == "dup":
        return (lambda n: n * n), "c·n²"
    return (lambda n: n * math.log2(n)), "c·nlog₂n"


def load(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    data = {(r["algo"], r["datatype"], int(r["n"])): r for r in rows}
    missing = [(a, t, n) for a in ALGOS for t in TYPES for n in SIZES if (a, t, n) not in data]
    if missing:
        sys.exit(f"Thiếu {len(missing)} dòng trong {path}, ví dụ {missing[0]}")
    return data


def main():
    data = load(SUMMARY)
    OUT.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    for key, prefix, label in METRICS:
        for dtype in TYPES:
            fig, ax = plt.subplots(figsize=(10, 5.4), dpi=175)
            handles_meas, handles_theo = [], []
            for algo in ALGOS:
                y = [float(data[(algo, dtype, n)][prefix + "_mean"]) for n in SIZES]
                e = [float(data[(algo, dtype, n)][prefix + "_std"] or 0) for n in SIZES]
                low = [min(err, val * 0.999) for err, val in zip(e, y)]  # không để thanh sai số chạm 0 trên trục log
                ax.errorbar(SIZES, y, yerr=[low, e], fmt=MARKERS[algo] + "-", color=COLORS[algo], lw=2.2,
                            ms=7, capsize=4, elinewidth=1.2, zorder=3)
                f, flabel = model(algo, dtype)
                logs = [math.log(y[k] / f(SIZES[k])) for k in range(4, 8)]
                c = math.exp(sum(logs) / 4)
                ax.plot(SIZES, [c * f(n) for n in SIZES], "--", color=COLORS[algo], lw=1.8, alpha=0.85, zorder=2)
                handles_meas.append(Line2D([], [], color=COLORS[algo], marker=MARKERS[algo], lw=2.2, ms=7, label=algo))
                handles_theo.append(Line2D([], [], color=COLORS[algo], ls="--", lw=1.8, label=f"{algo}: {flabel}"))
            ax.set_xscale("log", base=2)
            ax.set_yscale("log")
            ax.xaxis.set_major_locator(FixedLocator(SIZES))
            ax.xaxis.set_minor_formatter(NullFormatter())
            ax.set_xticks(SIZES, [f"{n // 1000}k" for n in SIZES])
            ax.set_xlabel("Kích thước n (trục log₂)", color="#1F3A4D")
            ax.set_ylabel(f"{label} (log)", color="#1F3A4D")
            ax.set_title(f"{label} — {dtype}  (cụm 2)", loc="left", fontsize=15, fontweight="bold", color="#1F3A4D")
            ax.grid(True, which="major", color="#E3E6EA", lw=0.8)
            ax.grid(True, which="minor", axis="y", color="#F3F4F6", lw=0.6)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            for side in ("left", "bottom"):
                ax.spines[side].set_color("#8A97A8")
            ax.legend(handles=handles_meas + handles_theo, loc="upper center", bbox_to_anchor=(0.5, -0.17),
                      ncol=3, frameon=False, fontsize=11)
            fig.text(0.01, 0.01, "Trung bình ± 1 độ lệch chuẩn (5 lần), máy TV2. Nét đứt: c·f(n), c = trung bình nhân y/f ở 4 cỡ lớn nhất.",
                     fontsize=8.5, color="#6B7684")
            fig.tight_layout(rect=(0, 0.03, 1, 1))
            path = OUT / f"fig_{key}_{dtype}_cum2.png"
            fig.savefig(path)
            plt.close(fig)
            print("Đã lưu", path)


if __name__ == "__main__":
    main()
