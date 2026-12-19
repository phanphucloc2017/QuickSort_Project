# Kiểm tra lượt TV3_19840_14786 ngày 19/12/2026

Bộ dữ liệu chung gồm 1.280 lần đo trên Windows của TV3. Mỗi tổ hợp thuật toán, dạng đầu vào và kích thước có đủ 5 lần lặp từ 0 đến 4. Mọi dòng đều có ok=true. Cả tám tệp riêng trùng với các dòng tương ứng trong raw_ALL.csv. Các tệp QS1–QS6 riêng vẫn được lưu trong thư mục đo gốc để tránh trùng tên với dữ liệu của TV1 và TV2.

Đã tính lại trung bình và độ lệch chuẩn mẫu của time_ms, cmp, assign, calls và max_depth. Cả 2.560 giá trị khớp trong sai số làm tròn. Không ghép raw_ALL.csv với raw_MS.csv và raw_HS.csv khi tổng hợp vì sẽ đếm lặp.

## Diễn giải kết quả

Ở 128.000 phần tử, MS có thời gian trung bình thấp hơn HS trên cả bốn dạng. Trên mảng ngẫu nhiên, mức giảm tương đối so với HS là 9,8%. Với mảng nhiều khóa trùng, chênh lệch chỉ khoảng 0,264 ms, nhỏ hơn độ lệch chuẩn của MS. Chưa đủ cơ sở để khái quát thứ hạng này cho mọi máy.

26 trong 256 nhóm có độ lệch chuẩn thời gian vượt 30% trung bình. Ngưỡng này chỉ dùng để rà soát. Xem results/phan_tich_TV3/dao_dong_tren_30pct.csv. Giữ đủ năm lần đo, không loại dữ liệu. Ở cỡ lớn nhất, hai nhóm này là QS1 trên mảng tăng và QS6 trên mảng nhiều khóa trùng.

Hình 12 dùng symlog vì QS5 có số phép gán bằng 0 ở một số kích thước. Không tính hệ số nhân cho chuỗi này. Các biểu đồ được tạo bằng Matplotlib từ CSV, chưa xuất bằng Google Sheets.

## Trước khi ghép báo cáo nhóm

Bổ sung cấu hình TV2 ở mục 2.2 và ảnh Accepted kèm runtime cho bài 50 và 912. Đối chiếu số mục, số hình và tài liệu tham khảo với bản chung. Thống nhất slide 14 với TV1 và TV2. Đây là phần TV3, chưa phải bản nộp chung.
