class Solution {
public:
    double myPow(double x, int n) {
        long long k = n; // Đổi kiểu trước khi đổi dấu INT_MIN.
        if (k < 0) {
            x = 1.0 / x;
            k = -k;
        }
        double result = 1;
        while (k > 0) {
            if (k % 2) result *= x;
            k /= 2;
            if (k) x *= x;
        }
        return result;
    }
};
