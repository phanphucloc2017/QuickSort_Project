# Nhật ký kiểm thử TV3

Môi trường kiểm thử là Linux x86_64, GCC 14.2.0, C++17 -O2. Chưa chạy CMD trong Windows hoặc gửi lời giải đến LeetCode.

| Thành phần | Bằng chứng |
|---|---|
| gen_data | Sinh lại 160 tệp, so số nguyên với data_test, khớp 160/160. |
| tests/test_sorts.cpp | Mỗi QS qua 1.000 mảng ngẫu nhiên, 9 biên, 7 toàn khóa bằng nhau và 4 tệp dữ liệu. Qua kiểm tra bộ đếm, seed, hai lượt đo, bảo toàn đầu vào và xử lý lỗi. |
| tests/test_ms.cpp | 1.000 ngẫu nhiên và 8 biên. Với [2,1] được cmp=1, assign=4, calls=3, max_depth=2. |
| tests/test_hs.cpp | 1.000 ngẫu nhiên và 8 biên. Với [2,1] được cmp=1, assign=3, calls=0, max_depth=0. |
| tests/test_frames.cpp | 8 × 1.000 chuỗi. Kiểm tra mảng đầu và cuối, giới hạn chỉ số và từ chối 31 phần tử. Không chứng minh mọi trạng thái trung gian trùng từng phép toán của src. |
| tests/test_leetcode_tv3.cpp | Bài 50 qua 5 tình huống, gồm INT_MIN. Bài 912 đối chiếu std::sort trên 1.000 mảng kích thước 0–999. |
| run_all | Bản hiện tiến độ đã chạy 320 lượt ở hai cỡ 1.000–2.000. Lượt chính kiểm tra Linux dùng mã trong RAR trước khi thêm thông báo tiến độ. |
| QS1 tăng dần | Cả 5 lần ở n=128.000 có 8.191.936.000 so sánh, 24.576.191.997 phép gán, 255.999 lời gọi và độ sâu 128.000. |

Khi chạy lại trên Windows, kiểm tra PASS và đính kèm cấu hình máy. Thời gian trên Linux chỉ để thử quy trình.
