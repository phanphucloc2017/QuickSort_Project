#include <iostream>   
#include <vector>     
#include <algorithm>  // Sử dụng swap và kiểm thử bằng sort

using namespace std;  

// Phân hoạch Lomuto với pivot là phần tử cuối
int partition(vector<int>& a, int left, int right) {

    int pivot = a[right];  // Chọn phần tử cuối làm pivot
    int i = left - 1;  // Chỉ số của phần tử nhỏ hơn pivot

    for (int j = left; j < right; j++) {
        if (a[j] <= pivot) {
            i++;
            swap(a[i], a[j]);  // Hoán đổi phần tử nhỏ hơn pivot lên trước
        }
    }

    swap(a[i + 1], a[right]);  // Đặt pivot vào vị trí đúng
    return i + 1;  // Trả về chỉ số của pivot
}

// Sắp xếp đoạn mảng từ left đến right bằng QuickSort
void quickSort(vector<int>& a, int left, int right) {

    // Điều kiện dừng: đoạn mảng có 0 hoặc 1 phần tử
    if (left >= right) {
        return;
    }

    // Phân hoạch và lấy vị trí mới của pivot
    int pivotIndex = partition(a, left, right);

    // Đệ quy sắp xếp bên trái pivot
    quickSort(a, left, pivotIndex - 1);

    // Đệ quy sắp xếp bên phải pivot
    quickSort(a, pivotIndex + 1, right);
}

// Hàm kiểm tra tính đúng đắn của QS1
bool testQS1(const vector<int>& data) {

    // Tạo hai bản sao từ mảng ban đầu
    vector<int> a = data;
    vector<int> b = data;

    // Sắp xếp mảng a bằng QuickSort tự viết
    quickSort(a, 0, static_cast<int>(a.size()) - 1);

    // Sắp xếp mảng b bằng hàm thư viện
    sort(b.begin(), b.end());

    // Trả về true nếu hai mảng giống nhau
    return a == b;
}

int main() {

    // Danh sách các mảng cần kiểm thử
    vector<vector<int>> testCases = {
        {7, 2, 9, 1, 6, 3, 5}, // Ngẫu nhiên
        {1, 2, 3, 4, 5},       // Tăng dần
        {5, 4, 3, 2, 1},       // Giảm dần
        {3, 1, 3, 2, 1},       // Nhiều phần tử trùng lặp
        {5, 5, 5, 5},          // Tất cả giống nhau
        {2, 1},                // Hai phần tử
        {9},                   // Một phần tử
        {}                     // Mảng rỗng
    };

    // Duyệt qua từng trường hợp kiểm thử
    for (int i = 0; i < static_cast<int>(testCases.size()); i++) {

        // Kiểm tra thuật toán trên mảng thứ i
        bool ok = testQS1(testCases[i]);

        // In kết quả kiểm thử
        cout << "Test " << i + 1 << ": "
             << (ok ? "PASS" : "FAIL") << endl;
    }

    // Kết thúc chương trình kiểm thử
    return 0;
}