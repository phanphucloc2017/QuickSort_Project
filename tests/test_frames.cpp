#include "../tools/frame.h"
#include <algorithm>
#include <cassert>
#include <climits>
#include <iostream>
#include <random>
#include <stdexcept>
int main() {
    std::mt19937 rng(42);
    for (auto make : {frames_qs1,frames_qs2,frames_qs3,frames_qs4,frames_qs5,frames_qs6,frames_ms,frames_hs}) {
        for (int t=0;t<1000;++t) {
            std::vector<int> a(t%31);
            for (int& x:a) x=int(rng()%11)-5;
            if (t==3) a={INT_MAX,INT_MIN,0};
            if (t==30) a.assign(30,7);
            auto steps=make(a);
            assert(steps.front().a==a);
            std::sort(a.begin(),a.end());
            assert(steps.back().a==a);
            for (auto& f:steps) {
                assert(f.a.size()==a.size() && !f.note.empty());
                for (int k:{f.lo,f.hi,f.i,f.j,f.pivot})
                    assert((a.empty() && k==0) || (k>=-1 && k<int(a.size())));
            }
        }
        try { make(std::vector<int>(31)); assert(false); }
        catch (const std::invalid_argument&) {}
    }
    std::cout<<"PASS 8000 frame sequences and size limits\n";
}
