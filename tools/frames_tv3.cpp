#include "frame.h"
#include <algorithm>
#include <stdexcept>
#include <utility>

namespace {
using namespace std;
// Tách việc ghi ảnh khỏi mã đo thời gian. Mọi đoạn trong Frame đều đóng.
struct Trace {
    vector<int> a;
    vector<Frame> steps;

    void save(int l,int r,string note,int i=-1,int j=-1,int pivot=-1) {
        steps.push_back({a,l,r,pivot,i,j,move(note)});
    }

    void quick(int l,int r,int id) {
        if (l>=r) return;
        int m=l+(r-l)/2;
        const int k = id == 1 ? r : m;
        int p=a[k];
        string pivot="Chốt = "+to_string(p);
        save(l,r,pivot,-1,-1,k);
        if (id==5) {
            int i=l-1,j=r+1;
            while (true) {
                do { ++i; } while (a[i]<p);
                do { --j; } while (a[j]>p);
                save(l,r,pivot+" | Quét từ hai đầu",i,j);
                if (i>=j) break;
                swap(a[i],a[j]);
                save(l,r,pivot+" | Đổi hai phần tử sai phía",i,j);
            }
            save(l,r,"Hoare chia sau vị trí "+to_string(j),j,j+1);
            quick(l,j,id);
            quick(j+1,r,id);
        } else {
            swap(a[k],a[r]);
            int b=l;
            for (int j=l;j<r;++j) {
                save(l,r,pivot+" | So sánh a[j] với chốt",b,j,r);
                if (a[j]<=p) {
                    swap(a[b],a[j]);
                    save(l,r,"Mở rộng vùng nhỏ hơn hoặc bằng chốt",b,j,r);
                    ++b;
                }
            }
            swap(a[b],a[r]);
            save(l,r,"Đặt chốt vào vị trí cuối cùng",-1,-1,b);
            quick(l,b-1,id);
            quick(b+1,r,id);
        }
    }

    void mergeSort(int l,int r) {
        if (l>=r) return;
        int mid=l+(r-l+1)/2;
        save(l,r,"Chia trước vị trí "+to_string(mid),mid-1,mid);
        mergeSort(l,mid-1);
        mergeSort(mid,r);
        auto tmp=a;
        int i=l,j=mid;
        for (int k=l;k<=r;++k) {
            bool left=j>r || (i<mid && tmp[i]<=tmp[j]);
            int from=left?i++:j++;
            a[k]=tmp[from];
            save(l,r,"Ghi "+to_string(a[k])+" từ tmp["+to_string(from)+"] vào a["+to_string(k)+"]",k);
        }
        save(l,r,"Đã trộn xong hai nửa");
    }

    void sift(int i,int n) {
        while (i<n/2) {
            int j=2*i+1;
            if (j+1<n && a[j+1]>a[j]) ++j;
            save(0,n-1,"So sánh cha với con lớn nhất",i,j);
            if (a[i]>=a[j]) break;
            swap(a[i],a[j]);
            save(0,n-1,"Đổi cha và con, tiếp tục vun đống",i,j);
            i=j;
        }
    }

    void heapSort(int n) {
        for (int i=n/2-1;i>=0;--i) sift(i,n);
        save(0,n-1,"Đã tạo đống cực đại");
        for (int end=n-1;end>0;--end) {
            swap(a[0],a[end]);
            save(0,end-1,"Cố định phần tử lớn nhất ở cuối",0,end);
            sift(0,end);
        }
    }
};

vector<Frame> build(vector<int> a,int id) {
    if (a.size()>30) throw invalid_argument("Toi da 30 so");
    Trace t{move(a),{}};
    int n=static_cast<int>(t.a.size());
    t.save(0,n-1,"Mảng ban đầu");
    if (id==7) t.mergeSort(0,n-1);
    else if (id==8) t.heapSort(n);
    else t.quick(0,n-1,id);
    t.save(0,n-1,"Đã sắp xếp tăng dần");
    return move(t.steps);
}
}
std::vector<Frame> frames_qs1(std::vector<int> a) { return build(std::move(a),1); }
std::vector<Frame> frames_qs4(std::vector<int> a) { return build(std::move(a),4); }
std::vector<Frame> frames_qs5(std::vector<int> a) { return build(std::move(a),5); }
std::vector<Frame> frames_ms(std::vector<int> a) { return build(std::move(a),7); }
std::vector<Frame> frames_hs(std::vector<int> a) { return build(std::move(a),8); }
