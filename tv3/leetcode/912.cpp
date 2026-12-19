#include <vector>
class Solution {
    void sort(std::vector<int>& a, std::vector<int>& tmp, int l, int r) {
        if (r-l < 2) return;
        int m = l+(r-l)/2;
        sort(a,tmp,l,m);
        sort(a,tmp,m,r);
        int i=l, j=m;
        for (int k=l;k<r;++k) {
            if (j==r || (i<m && a[i]<=a[j])) tmp[k]=a[i++];
            else tmp[k]=a[j++];
        }
        for (int k=l;k<r;++k) a[k]=tmp[k];
    }
public:
    std::vector<int> sortArray(std::vector<int>& nums) {
        std::vector<int> tmp(nums.size());
        sort(nums,tmp,0,static_cast<int>(nums.size()));
        return nums;
    }
};
