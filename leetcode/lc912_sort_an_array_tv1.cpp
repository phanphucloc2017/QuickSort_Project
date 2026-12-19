#include <vector>
#include <algorithm>

using namespace std;

// LeetCode 912 - Sort an Array
// TV1 - QuickSort QS5: Hoare, pivot giữa
class Solution {
private:
    // Phân hoạch Hoare
    int partitionQS5(vector<int>& a, int left, int right) {
        // Chọn giá trị phần tử giữa làm pivot
        int pivot = a[left + (right - left) / 2];

        // Khởi tạo hai con trỏ
        int i = left - 1;
        int j = right + 1;

        while (true) {
            // Di chuyển i từ trái sang phải
            do {
                i++;
            } while (a[i] < pivot);

            // Di chuyển j từ phải sang trái
            do {
                j--;
            } while (a[j] > pivot);

            // Trả về ranh giới phân hoạch
            if (i >= j)
                return j;

            // Hoán đổi hai phần tử
            swap(a[i], a[j]);
        }
    }

    // QuickSort sử dụng phân hoạch Hoare
    void quickSortQS5(vector<int>& a, int left, int right) {
        // Điều kiện dừng đệ quy
        if (left >= right)
            return;

        // Xác định ranh giới phân hoạch
        int splitIndex = partitionQS5(a, left, right);

        // Đệ quy sắp xếp hai đoạn mảng
        quickSortQS5(a, left, splitIndex);
        quickSortQS5(a, splitIndex + 1, right);
    }

public:
    // Hàm được LeetCode gọi để kiểm thử
    vector<int> sortArray(vector<int>& nums) {
        quickSortQS5(nums, 0, (int)nums.size() - 1);
        return nums;
    }
};