class Solution {
public:
    double myPow(double x, int n) {

        // Tránh tràn số khi đổi dấu INT_MIN
        long long k = n;

        // Tăng độ chính xác của các phép tính trung gian
        long double base = x;
        long double result = 1.0L;

        // Xử lý số mũ âm
        if (k < 0) {
            base = 1.0L / base;
            k = -k;
        }

        // Lũy thừa nhanh bằng bình phương liên tiếp
        while (k > 0) {

            // Nếu số mũ lẻ, nhân vào kết quả
            if (k % 2)
                result *= base;

            // Chia đôi số mũ
            k /= 2;

            // Bình phương cơ số
            if (k)
                base *= base;
        }

        // Chuyển về double theo yêu cầu LeetCode
        return static_cast<double>(result);
    }
};
