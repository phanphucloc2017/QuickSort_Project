#include <algorithm>
#include <cassert>
#include <climits>
#include <random>
#define Solution Power
#include "../tv3/leetcode/50.cpp"
#undef Solution
#include "../tv3/leetcode/912.cpp"
int main(){
    Power p;
    assert(p.myPow(2,-3)==0.125 && p.myPow(-1,INT_MIN)==1);
    assert(p.myPow(3,0)==1 && p.myPow(-2,3)==-8 && p.myPow(0,4)==0);
    std::mt19937 rng(17);
    for (int n=0;n<1000;++n){
        std::vector<int> a(n);
        for(auto& v:a) v=int(rng()%101)-50;
        auto b=a;
        std::sort(b.begin(),b.end());
        assert(Solution().sortArray(a)==b);
    }
}
