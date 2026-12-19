# Phiếu đọc mã TV1 • Nguyễn Quốc Thái

Bản nháp để Thái kiểm tra và trao đổi với nhóm. Phạm vi là mã trong bản RAR, chưa gửi cho thành viên khác.

1. **qs1.cpp – partition.** Với đầu vào tăng, điều kiện LE luôn đúng. Các phép đổi a[i] với chính nó vẫn cộng ba phép gán theo quy ước. Ở n = 128.000, kiểm tra cmp = 8.191.936.000 và độ sâu 128.000. Bộ đếm cần kiểu 64 bit. Không bỏ phép tự đổi khi so với mã hiện tại.
2. **qs1.cpp – quickSortSmallFirst.** Bản mở rộng chỉ đệ quy vào nhánh nhỏ, giúp giảm độ sâu. Mỗi lượt vẫn quét phần còn lại nên trên mảng tăng số so sánh vẫn bậc hai. Giữ hàm gốc ở sort_QS1 để biểu đồ chính phản ánh đúng thiết kế. Dùng mảng tăng 1.000 phần tử để so độ sâu của hai bản.
3. **qs4.cpp – partitionQS4.** Chọn chỉ số giữa không bảo đảm lấy trung vị giá trị. Với [5, 4, 1, 3, 2] chốt 1 về đầu. Nên dùng ví dụ này khi giải thích vì sao dữ liệu tăng có thể chia đều nhưng dữ liệu bất kỳ thì không.
4. **qs4.cpp – điều kiện LE.** Khi mọi khóa bằng nhau, cả đoạn còn lại vào nhánh trái. Trên 30 số bằng nhau, cmp = 435. Nên đối chiếu với QS6 để tách tác động của cách phân hoạch khỏi tác động của cách chọn chốt.
5. **qs5.cpp – partitionQS5.** Giá trị j là ranh giới hai đoạn, chưa chắc là vị trí cố định của chốt. Giữ [l,j] và [j+1,r]. Với [2,1] hai con trỏ gặp chéo sau một lần đổi. Điều kiện nghiêm ngặt LT và GT cho phép dừng khi gặp khóa bằng chốt.
6. **gen_data.cpp – make_seed.** Seed có thành phần loại dữ liệu. Mảng tăng và giảm cùng n và rep không nhất thiết là hoán vị của cùng mảng random. Không diễn giải khác biệt thời gian như một thí nghiệm chỉ đảo thứ tự cùng tập khóa. Đã đối chiếu 160 tệp trong data_test với dữ liệu sinh lại theo từng số nguyên, tất cả đều khớp.
7. **gen_data.cpp – đối số max_n.** Có thể nhập một ngưỡng dương nhỏ hơn 1.000 mà không tạo được bộ nào. Đề xuất báo lỗi nếu không sinh file, hoặc in số file đã tạo để tránh nhầm một thư mục rỗng với một lần sinh thành công.

## Điểm phối hợp TV2

- common.cpp chỉ ánh xạ tên QS1–QS6. run_all.cpp gọi trực tiếp con trỏ hàm nên vẫn chạy MS và HS. Nếu nhóm muốn gọi run("MS", ...) và run("HS", ...), cần phối hợp TV2 bổ sung đăng ký và sửa toàn bộ lệnh link liên quan.
- Khi có bản chứng minh TV2, kiểm tra cây đệ quy có cộng đủ chi phí theo tầng và lá, phân biệt kỳ vọng với cận xấu nhất, nêu giả thiết khóa phân biệt cho QS2 và xử lý khóa trùng cho QS6. Chưa có tài liệu đó trong RAR.
