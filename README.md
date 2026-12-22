# QuickSort_Project: Đề 5. Giải thuật đệ quy và phân tích QuickSort

Bài tập lớn môn Phân tích và Thiết kế Thuật toán. Nhóm hiện thực 6 biến thể QuickSort, MergeSort và HeapSort
bằng C++17, đo thời gian và số phép toán trên 4 loại dữ liệu × 8 cỡ × 5 lần, rồi đối chiếu với lý thuyết.

| Thành viên | Phụ trách | Thuật toán | Hạ tầng | LeetCode |
|---|---|---|---|---|
| TV1 Phúc Lộc | Cụm 1: QuickSort cơ bản | QS1, QS4, QS5 | `STANDARDS.md`, `gen_data.cpp`, `run_tv1.cpp` | 912 |
| TV2 Cao Kỳ | Cụm 2: cải tiến chọn chốt và phân hoạch | QS2, QS3, QS6 | `common.h`, `common.cpp`, `run_tv2.cpp` | 75, 215 |
| TV3 Quốc Thái | Cụm 3: đối chứng và tổng hợp | MS, HS | `run_all.cpp`, `aggregate.cpp`, `frame.h`, `viewer.cpp` | 50, 912 |

Quy chuẩn chung (quy ước đếm, bộ dữ liệu, schema CSV, quy chuẩn biểu đồ) nằm trong [`STANDARDS.md`](STANDARDS.md).
Khi README và STANDARDS khác nhau, theo STANDARDS.

## 1. Tám thuật toán

| ID | Tên | Chốt | Phân hoạch | File | Người viết |
|---|---|---|---|---|---|
| QS1 | Chốt cố định | `a[hi]` | Lomuto | `src/qs1.cpp` | TV1 |
| QS2 | Chốt ngẫu nhiên | `uniform_int_distribution(lo, hi)`, `mt19937` seed = rep | Lomuto | `src/qs2.cpp` | TV2 |
| QS3 | Median-of-three | trung vị `a[lo]`, `a[mid]`, `a[hi]` | Lomuto | `src/qs3.cpp` | TV2 |
| QS4 | Phân hoạch Lomuto | `a[mid]` | Lomuto | `src/qs4.cpp` | TV1 |
| QS5 | Phân hoạch Hoare | `a[mid]` | Hoare, đệ quy `(lo, j)` và `(j+1, hi)` | `src/qs5.cpp` | TV1 |
| QS6 | Phân hoạch 3 nhánh | `a[mid]` | Dijkstra: nhỏ hơn, bằng, lớn hơn | `src/qs6.cpp` | TV2 |
| MS | MergeSort top-down | | trộn ổn định, mảng phụ cấp phát một lần | `src/ms.cpp` | TV3 |
| HS | HeapSort | | build-heap + siftDown bằng vòng lặp | `src/hs.cpp` | TV3 |

Các biến thể QuickSort chính đệ quy hai nhánh cần sắp xếp, không chuyển sang Insertion Sort ở đoạn nhỏ. MergeSort đệ quy top-down; HeapSort dùng vòng lặp.
`src/qs1.cpp` có thêm bản QS1 đệ quy nhánh nhỏ trước, chỉ dùng cho nghiên cứu mở rộng (ID `QS1` vẫn là bản gốc).

## 2. Cấu trúc thư mục

```
src/        8 thuật toán; common.h (bộ đếm, hàm đo run), common.cpp (gọi QS1..QS6 theo tên)
tools/      gen_data.cpp           sinh dữ liệu (TV1)
            run_tv1.cpp            đo cụm 1: QS1, QS4, QS5 (TV1)
            run_qs1_extension.cpp  nghiên cứu mở rộng QS1 (TV1)
            run_tv2.cpp            đo cụm 2: QS2, QS3, QS6 (TV2)
            run_all.cpp            đo chung 8 thuật toán trên một máy (TV3)
            aggregate.cpp          tổng hợp trung bình, độ lệch chuẩn (TV3)
            frame.h, viewer.cpp    khung minh họa từng bước (TV3)
            frames_tv3.cpp         frames của QS1, QS4, QS5, MS và HS
            frames_tv2.cpp         frames_qs2, frames_qs3, frames_qs6 (dùng chung với viewer)
            check_frames_tv2.cpp   kiểm tra và in thử frames của TV2
            README_TV1.md, README_QS1_extension.md, README_TV2.md   hướng dẫn chi tiết từng phần
tests/      test_sorts.cpp (QS1..QS6), test_ms.cpp, test_hs.cpp, check_ms_common.cpp,
            ms_test_counters.h, test_frames.cpp, test_leetcode_tv3.cpp
leetcode/   lc912_sort_an_array_tv1.cpp (TV1); lc75_sort_colors.cpp, lc215_kth_largest.cpp (TV2)
tv3/        lời giải LeetCode 50, 912; tài liệu lý thuyết và công cụ report.py
review/     biên bản review chéo (REVIEW_TV3_by_TV2.md, ...)
data_test/  160 file dữ liệu (4 loại × 8 cỡ × 5 lần), giống hệt kết quả của gen_data
data/       dữ liệu tự sinh lại (không đẩy lên Git)
results/    raw_<ID>.csv, raw_ALL.csv, summary*.csv, machine_TVx.txt
figs/       ảnh biểu đồ theo cụm và so sánh chung
report/     Phan_TV3.docx, Slide_TV3_10-14.pptx, Kiem_tra_TV3.md (tài liệu TV3)
.vscode/    task biên dịch và chạy cho Windows (MSYS2 UCRT64 g++)
0_Chay_TV3.cmd, 1_Do_TV3.cmd, 2_Bao_cao.cmd, 3_Viewer.cmd   công cụ chạy trên Windows
```

## 3. Môi trường

- C++17, GCC (nhóm dùng MSYS2 UCRT64 `g++` trên Windows 11), cờ `-O2 -std=c++17`.
- Mọi lệnh dưới đây chạy tại **thư mục gốc repo** trong PowerShell. Trên Linux/WSL bỏ đuôi `.exe` và đổi `.\build\x.exe` thành `./build/x`.
- Tạo thư mục build một lần: `New-Item -ItemType Directory -Path build -Force | Out-Null`.
- **Ngăn xếp:** QS1 trên sorted/reversed có thể đạt độ sâu đệ quy bằng n (trường hợp các khóa phân biệt); QS1, QS2, QS3, QS4 (Lomuto) trên `dup` có thể có độ sâu
  cỡ n/10 với bộ dữ liệu 10 khóa. Stack mặc định trên Windows có thể không đủ. Khi đo các ca này, biên dịch thêm `"-Wl,--stack,268435456"`
  (256 MiB, MinGW, mức dự phòng). Lượt đo chung đã lưu dùng 128 MiB theo `results/machine_TV3.txt`. Trên Linux/WSL dùng `ulimit -s unlimited`. `run_tv1` chủ động bỏ qua các ca QS1/QS4 có nguy cơ tràn (xem `tools/README_TV1.md`).

## 4. Chạy lại toàn bộ từ đầu

```powershell
git clone https://github.com/phanphucloc2017/QuickSort_Project.git
cd QuickSort_Project
git rev-parse HEAD
g++ --version
New-Item -ItemType Directory -Path build -Force | Out-Null
```

Nếu đã clone thì chỉ cần vào thư mục gốc, kiểm tra commit và phiên bản trình biên dịch. Khi tái lập hoặc quay demo, checkout đúng commit nộp bài. Ghi kết quả mới vào đường dẫn riêng, không ghi đè CSV gốc dùng trong báo cáo.

### 4.1. Sinh dữ liệu (có thể bỏ qua vì `data_test/` đã có sẵn)

```powershell
g++ -O2 -std=c++17 tools/gen_data.cpp -o build/gen_data.exe
.\build\gen_data.exe data          # đủ bộ: 160 file, khoảng 39 MB
.\build\gen_data.exe data_nho 4000 # chỉ các cỡ <= 4000, để thử nhanh
```

Seed dữ liệu = `(loại+1)*1000003 + n*31 + rep`, sinh bằng `mt19937` và `rng() % M`, nên mọi máy ra cùng bộ dữ liệu.

### 4.2. Kiểm thử tính đúng

```powershell
# QS1..QS6: 1000 mảng ngẫu nhiên n = 0..50, 9 ca biên, mảng toàn số bằng nhau, 4 file dữ liệu thật, bộ đếm, seed
g++ -O2 -std=c++17 -Wall -Wextra -Wpedantic src/common.cpp src/qs1.cpp src/qs2.cpp src/qs3.cpp src/qs4.cpp src/qs5.cpp src/qs6.cpp tests/test_sorts.cpp -o build/test_sorts.exe
.\build\test_sorts.exe

# MergeSort và HeapSort
g++ -O2 -std=c++17 -DMS_SELF_TEST src/ms.cpp tests/test_ms.cpp -o build/test_ms.exe;  .\build\test_ms.exe
g++ -O2 -std=c++17 src/hs.cpp tests/test_hs.cpp -o build/test_hs.exe;                .\build\test_hs.exe
g++ -O2 -std=c++17 src/ms.cpp tests/check_ms_common.cpp -o build/check_ms.exe;      .\build\check_ms.exe

# Từng file của TV1 có test riêng
g++ -O2 -std=c++17 -DQUICKSORT_STANDALONE_TEST src/qs1.cpp -o build/test_qs1.exe;   .\build\test_qs1.exe
```

### 4.3. Đo từng cụm trên máy của người phụ trách

Số phép toán có thể đối chiếu giữa các máy nếu dùng cùng mã nguồn và dữ liệu (riêng QS2 còn phụ thuộc cách cài đặt thư viện phân phối ngẫu nhiên). Mỗi người ghi cấu hình máy vào `results/machine_TVx.txt`.

| Cụm | Lệnh chính | Kết quả | Chi tiết |
|---|---|---|---|
| TV1: QS1, QS4, QS5 | `run_tv1.exe 128000 data_test results/raw_TV1.csv` | `results/raw_TV1.csv` | `tools/README_TV1.md` |
| TV2: QS2, QS3, QS6 | `run_tv2.exe 128000 data_test results` | `results/raw_QS2.csv`, `raw_QS3.csv`, `raw_QS6.csv` | `tools/README_TV2.md` |
| TV3: MS, HS | lấy từ lần chạy chung `run_all` (mục 4.4) | `raw_MS.csv`, `raw_HS.csv` | |

Biên dịch cụm 2 (cần cờ stack vì QS2, QS3 trên `dup` n = 128000 sâu khoảng 13 000):

```powershell
g++ -O2 -std=c++17 -Wall -Wextra -Wpedantic "-Wl,--stack,268435456" src/qs2.cpp src/qs3.cpp src/qs6.cpp tools/run_tv2.cpp -o build/run_tv2.exe
.\build\run_tv2.exe 128000
```

`run_tv1` và `run_tv2` ghi và lưu ngay từng dòng; nếu bị ngắt, chạy lại đúng lệnh cũ sẽ đo tiếp phần còn thiếu. Các đường dẫn ở bảng trên là đường dẫn lịch sử của nhóm; khi đo mới, dùng CSV/thư mục đầu ra khác và chỉ tiếp tục một lượt đo trên cùng máy.

### 4.4. Chạy chung 8 thuật toán trên một máy (máy TV3)

Thời gian trong biểu đồ so sánh chéo 8 thuật toán phải lấy từ một lần chạy trên cùng một máy. Bộ kết quả đã lưu gồm 1280 lượt hợp lệ, 256 nhóm, mỗi nhóm 5 rep, trên máy TV3. Lượt cũ sử dụng stack 128 MiB. Khi chạy mới trên MinGW, lệnh dưới đây dự phòng 256 MiB.

```powershell
g++ -O2 -std=c++17 "-Wl,--stack,268435456" tools/run_all.cpp src/common.cpp src/qs1.cpp src/qs2.cpp src/qs3.cpp src/qs4.cpp src/qs5.cpp src/qs6.cpp src/ms.cpp src/hs.cpp -o build/run_all.exe
.\build\run_all.exe data_test results_all 128000
```

Thư mục kết quả phải là tên mới. Chương trình ghi vào `results_all.partial` và chỉ đổi tên thành `results_all`
khi mọi lượt đúng. Nếu còn thư mục .partial, chương trình báo đường dẫn và dừng. Dùng tên đầu ra mới để giữ nguyên phần đã đo. Chưa hỗ trợ nối tiếp lần đo bị ngắt.
Để thử nhanh, dùng `.\build\run_all.exe data_test results_demo 1000` (160 dòng, 8 thuật toán × 4 loại × 5 rep). Tên thư mục đầu ra phải chưa tồn tại.

Trên Windows có thể chạy `.\1_Do_TV3.cmd` để tự biên dịch, sinh lại dữ liệu, đo đủ 1280 lượt và tổng hợp vào thư mục mới `results/TV3_*`. QS1 ở cỡ lớn có thể mất nhiều thời gian. Script giả định MSYS2 UCRT64 tại `C:\msys64\ucrt64\bin` hoặc `g++` có trong PATH.
Không ghi đè bộ CSV đã nộp trong `results/` bằng lần đo mới. Khi so sánh thời gian, ghi cấu hình máy của từng lượt.

### 4.5. Tổng hợp số liệu

```powershell
g++ -O2 -std=c++17 tools/aggregate.cpp -o build/aggregate.exe
.\build\aggregate.exe results_all/summary.csv results_all/raw_ALL.csv   # bảng chung mới: 256 dòng
# Tổng hợp lại dữ liệu TV1 đã lưu, ghi ra file mới
.\build\aggregate.exe build/summary_TV1_recheck.csv results/raw_TV1.csv
# Nếu đã có các CSV riêng TV2 từ run_tv2:
# .\build\aggregate.exe build/summary_TV2_recheck.csv results/raw_QS2.csv results/raw_QS3.csv results/raw_QS6.csv
```

Không gộp `raw_ALL.csv` cùng các CSV con của chính lượt đo đó (sẽ trùng bản ghi). Bộ kết quả chung đã lưu tại `results/raw_ALL.csv` và `results/summary.csv`.

`summary*.csv` có các cột `algo,datatype,n,reps` và `<chỉ số>_mean`, `<chỉ số>_std` cho `time_ms, cmp, assign, calls, max_depth`.

### 4.6. Vẽ biểu đồ

Nhập `summary*.csv` vào Google Sheets, vẽ theo sheet "Mẫu biểu đồ" (màu cố định, trục log-log, thanh sai số = độ lệch chuẩn).
Đường lý thuyết c·f(n): c là trung bình nhân của T/f(n) ở 4 cỡ lớn nhất.
Dùng f(n) = n·log2(n) cho đa số trường hợp; dùng f(n) = n² cho QS1 trên sorted/reversed và cho các bản Lomuto
(QS1, QS2, QS3, QS4) trên `dup`. Với QS6 trên `dup` (tối đa 10 khóa phân biệt cố định), mô hình tuyến tính f(n) = n phù hợp hơn. Kiểm nhanh bằng tỉ số T(2n)/T(n): gần 2 với n hoặc n log n (n log n có tỉ số lý thuyết 2·(1 + 1/log2(n))), gần 4 với n². Tỉ số thực nghiệm chỉ hỗ trợ nhận xét, không thay thế chứng minh.
Ảnh xuất ra đặt trong `figs/` với tên `fig_<metric>_<datatype>_<cum1|cum2|cum3|all>.png`.

Hiện repo có 12 hình `cum1`, 12 hình `cum3` và 12 hình `all`; chưa có hình `cum2` riêng. TV3 đã dùng Matplotlib để tạo hình `cum3` và `all` từ CSV (xem `report/Kiem_tra_TV3.md`). Đây là điểm khác quy chuẩn Google Sheets trong STANDARDS; nhóm cần thống nhất trước khi nộp. Công cụ phụ trợ `.\2_Bao_cao.cmd` dùng Python 3, matplotlib, numpy, python-docx, không tham gia đo thuật toán C++. Chạy sau `1_Do_TV3.cmd` để đọc lượt đo mới nhất (cần đủ 8 CSV con, CSV chung, summary và thông tin máy), hoặc truyền đường dẫn thư mục lượt đo đầy đủ. Thư mục `results/` đang lưu không chứa đủ 8 CSV con nên không truyền trực tiếp cho script này.

### 4.7. Minh họa trực quan

```powershell
g++ -std=c++17 -O2 tools/viewer.cpp tools/frames_tv2.cpp tools/frames_tv3.cpp -o build/viewer_tv3.exe
.\build\viewer_tv3.exe
# Hoặc để script tự biên dịch và chạy:
.\3_Viewer.cmd
.\3_Viewer.cmd 7 2 9 1 6 3 5
```

Phím 1–6 chọn QS1–QS6, 7 chọn MS, 8 chọn HS; mũi tên trái/phải lùi/tiếp, Space chạy/tạm dừng, R từ đầu, Q thoát. Mảng tự chọn tối đa 30 số nguyên. Số bước mô phỏng không phải chỉ số `cmp`.

Các hàm minh họa theo giao diện trong `tools/frame.h`:

```cpp
struct Frame { std::vector<int> a; int lo, hi, pivot, i, j; std::string note; };
std::vector<Frame> frames_qs1(std::vector<int> a);   // ... frames_qs6, frames_ms, frames_hs (n <= 30)
```

Kiểm thử toàn bộ frames đã tích hợp:

```powershell
g++ -O2 -std=c++17 tools/frames_tv2.cpp tools/frames_tv3.cpp tests/test_frames.cpp -o build/test_frames.exe
.\build\test_frames.exe
```

Kiểm tra và in thử các hàm độc lập của TV2:

```powershell
g++ -O2 -std=c++17 -Wall -Wextra tools/frames_tv2.cpp tools/check_frames_tv2.cpp -o build/check_frames_tv2.exe
.\build\check_frames_tv2.exe                       # kiểm tra 3000 mảng
.\build\check_frames_tv2.exe QS6 4 1 6 2 5 3 5 1   # in từng bước
```

Viewer liên kết cả hai tệp. Với QS6, màu xanh dương chỉ vùng nhỏ hơn chốt, xanh lá chỉ vùng bằng chốt, vàng chỉ vùng chưa xét và đỏ chỉ vùng lớn hơn chốt.

### 4.8. Nghiên cứu mở rộng

- TV1: QS1 đệ quy nhánh nhỏ trước, so `max_depth` với QS1 gốc. Xem `tools/README_QS1_extension.md`.
- TV2, TV3: bổ sung khi có (mục 2.9.5 của báo cáo).

### 4.9. Bài luyện tập LeetCode

| Bài | Người làm | Lời giải | Ý tưởng |
|---|---|---|---|
| 912 Sort an Array | TV1, TV3 | `leetcode/lc912_sort_an_array_tv1.cpp`, `tv3/leetcode/912.cpp` | QS5 (TV1); MergeSort (TV3) |
| 75 Sort Colors | TV2 | `leetcode/lc75_sort_colors.cpp` | một lần phân hoạch 3 nhánh quanh 1, O(n) |
| 215 Kth Largest Element | TV2 | `leetcode/lc215_kth_largest.cpp` | QuickSelect chốt ngẫu nhiên + 3 nhánh, trung bình O(n) |
| 50 Pow(x, n) | TV3 | `tv3/leetcode/50.cpp` | lũy thừa nhanh, T(n) = T(n/2) + O(1) |

Test cục bộ: `g++ -O2 -std=c++17 -DLOCAL_TEST leetcode/lc75_sort_colors.cpp -o build/lc75.exe; .\build\lc75.exe`.
Khi nộp lên LeetCode, dùng lời giải theo giao diện `class Solution`. Các file lời giải không có `main()` không chạy trực tiếp như chương trình thực nghiệm. Ảnh Accepted cần được đối chiếu và lưu trong báo cáo/Drive nhóm.

### 4.10. Task VS Code (Windows)

`Ctrl+Shift+P` → Tasks: Run Task:

- `TV1: Bien dich va chay test QS1, QS4, QS5` (mặc định `Ctrl+Shift+B`, mở file qs1/qs4/qs5 trước)
- `TV1: Do QS1 cai tien (180 luot)`
- `TV2: Do cum 2 (QS2, QS3, QS6)`: biên dịch có cờ stack, đo 480 lượt, tạo `summary_TV2.csv`
- `TV2: Kiem tra frames va LeetCode 75, 215`

## 5. Giao diện lập trình chung

Mỗi thuật toán có chữ ký `void sort_X(std::vector<int>& a, unsigned seed)`, sắp xếp tại chỗ; chỉ QS2 dùng `seed`.

```cpp
#include "../src/common.h"          // từ thư mục tools/
std::vector<int> data = {7, 2, 9, 1, 6, 3, 5};
Result r1 = run(sort_QS2, data, 0); // truyền con trỏ hàm: dùng được cho cả 8 thuật toán
Result r2 = run("QS2", data, 0);    // theo tên: QS1..QS6, cần liên kết src/common.cpp
// r.time_ms, r.cmp, r.assign, r.calls, r.max_depth, r.ok
```

`run` giữ nguyên dữ liệu của người gọi. ID không hợp lệ làm `run` ném `std::invalid_argument`.
Trong thuật toán: so sánh giá trị phần tử dùng `LT`, `LE`, `GT`, `GE`; hoán đổi dùng `SWAP`; ghi một phần tử dùng `SET`;
hàm đệ quy đặt `Scope scope;` ở dòng đầu.

## 6. Quy ước đo

- Lượt 1 bật bộ đếm, ghi `cmp`, `assign`, `calls`, `max_depth`. Lượt 2 tắt bộ đếm, đo `time_ms` bằng `steady_clock`.
  Với n ≤ 4000, lượt đo thời gian lặp 20 lần rồi lấy trung bình; với n lớn hơn chạy một lần.
- Mỗi lượt dùng bản sao mới và cùng seed. Sao chép mảng, tạo kết quả chuẩn bằng `std::sort` và đối chiếu đều nằm ngoài khoảng đo.
- `ok` chỉ đúng khi lượt đếm và mọi lượt đo thời gian đều cho kết quả đúng.
- `cmp`: mỗi so sánh giữa hai giá trị phần tử = 1 (QS3 tính cả 2–3 so sánh chọn trung vị, QS6 tính cả hai so sánh khi có).
  `assign`: mỗi lần ghi ô mảng = 1, `SWAP` = 3 (kể cả đổi một ô với chính nó), MergeSort tính cả ghi vào mảng phụ.
  `calls`: mỗi lần vào hàm đệ quy = 1, kể cả đoạn rỗng hoặc một phần tử; HeapSort không đệ quy nên `calls = 0`.
  `max_depth`: lời gọi gốc có độ sâu 1. So sánh chỉ số và gán biến điều khiển không được đếm.
- Bộ đếm là biến `thread_local` dùng cờ bật/tắt lúc chạy; lượt đo thời gian vẫn tốn chi phí kiểm tra cờ, như nhau cho cả 8 thuật toán.
- Chuỗi chốt của QS2 phụ thuộc cách thư viện chuẩn cài `uniform_int_distribution`, nên `cmp` của QS2 có thể khác giữa các trình biên dịch.
- Schema CSV: `algo,datatype,n,rep,time_ms,cmp,assign,calls,max_depth,ok`.

## 7. Liêm chính học thuật

Số liệu trong báo cáo do nhóm tự đo trên máy ghi trong `results/machine_TVx.txt`; nộp kèm `gen_data.cpp` và CSV thô.
Một phần mã được soạn với sự hỗ trợ của công cụ AI: ChatGPT/Codex (tích hợp `common.h` và các file QS), Claude của Anthropic
(`run_tv2.cpp`, `frames_tv2.cpp`, `check_frames_tv2.cpp`, hai lời giải LeetCode của TV2, nháp biên bản review).
Các công cụ này được ghi trong Tài liệu tham khảo. Mọi thành viên phải đọc, chạy lại và giải thích được từng dòng mã.

## 8. Bộ kết quả và tài liệu hiện có

| Hạng mục | Nội dung đã lưu trong repo |
|---|---|
| Mã nguồn và dữ liệu | 8 thuật toán, bộ đếm, bài kiểm thử, 160 file trong `data_test/` |
| Thực nghiệm chung | `results/raw_ALL.csv`: 1280 dòng; `results/summary.csv`: 256 nhóm; tất cả ok=true |
| Thực nghiệm TV1 | `raw_TV1.csv` (400 dòng), `summary_TV1.csv` (80 nhóm); các ca bỏ qua được giải thích trong hướng dẫn TV1 |
| Mở rộng TV1 | `raw_QS1_extension.csv` (180 dòng), `summary_QS1_extension.csv` (36 nhóm); so sánh QS1 gốc và QS1_SMALL_FIRST |
| Thực nghiệm TV2 | Có công cụ đo riêng và thông tin máy; dữ liệu đủ QS2/QS3/QS6 nằm trong raw_ALL.csv; chưa có CSV riêng TV2 trong repo |
| Thực nghiệm TV3 | `raw_MS.csv`, `raw_HS.csv`, `machine_TV3.txt`, bảng phân tích, tài liệu TV3 |
| Biểu đồ | 36 ảnh: 12 cum1, 12 cum3, 12 all |
| Minh họa | Viewer tích hợp đủ 8 thuật toán; chạy bằng `3_Viewer.cmd` |
| LeetCode | Mã nguồn các bài 75, 215, 50 và hai lời giải 912 |

Các file Word/slide riêng trong repo không thay thế báo cáo ghép, bản PDF, slide cuối cùng và video demo của nhóm. Khi nộp bài, dùng đúng commit đã quay demo, giữ nguyên dữ liệu và kết quả gốc; nộp đường dẫn các tài liệu theo yêu cầu giảng viên.
