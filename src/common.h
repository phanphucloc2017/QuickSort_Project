#pragma once

#include <algorithm>
#include <chrono>
#include <map>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

struct Result {
    double time_ms = 0;
    long long cmp = 0, assign = 0, calls = 0;
    int max_depth = 0;
    bool ok = false;
};

namespace sort_measure {
struct Counters {
    long long cmp = 0, assign = 0, calls = 0;
    int depth = 0, max_depth = 0;
};

// Chỉ trỏ tới bộ đếm trong lượt đếm phép toán.
inline thread_local Counters* active = nullptr;

class CountingPass {
    Counters* previous;
public:
    explicit CountingPass(Counters* current) : previous(active) { active = current; }
    ~CountingPass() { active = previous; }
    CountingPass(const CountingPass&) = delete;
    CountingPass& operator=(const CountingPass&) = delete;
};

inline void comparison() {
    if (active) ++active->cmp;
}
}

inline bool LT(int a, int b) { sort_measure::comparison(); return a < b; }
inline bool LE(int a, int b) { sort_measure::comparison(); return a <= b; }
inline bool GT(int a, int b) { sort_measure::comparison(); return a > b; }
inline bool GE(int a, int b) { sort_measure::comparison(); return a >= b; }

inline void SET(int& dst, int value) {
    if (sort_measure::active) ++sort_measure::active->assign;
    dst = value;
}
inline void SWAP(int& a, int& b) {
    if (sort_measure::active) sort_measure::active->assign += 3;
    std::swap(a, b);
}

// Khai báo Scope scope; ngay đầu hàm đệ quy, trước điều kiện dừng.
class Scope {
    sort_measure::Counters* counters;
public:
    Scope() : counters(sort_measure::active) {
        if (counters) {
            ++counters->calls;
            ++counters->depth;
            counters->max_depth = std::max(counters->max_depth, counters->depth);
        }
    }
    ~Scope() { if (counters) --counters->depth; }
    Scope(const Scope&) = delete;
    Scope& operator=(const Scope&) = delete;
};

using SortFunction = void (*)(std::vector<int>&, unsigned);
void sort_MS(std::vector<int>& a, unsigned seed);

namespace sort_measure {
inline std::map<std::string, SortFunction>& algorithms() {
    static std::map<std::string, SortFunction> table;
    return table;
}
}

// Trong main, đăng ký các thuật toán đã liên kết trước khi gọi run.
// Ví dụ: register_sort("MS", sort_MS);
inline void register_sort(const std::string& id, SortFunction function) {
    if (id.empty() || !function) throw std::invalid_argument("Ma hoac ham sap xep rong");
    sort_measure::algorithms()[id] = function;
}

inline Result run(const std::string& algo_id, std::vector<int> a, unsigned seed) {
    const auto& algorithms = sort_measure::algorithms();
    auto found = algorithms.find(algo_id);
    if (found == algorithms.end())
        throw std::invalid_argument("Thuat toan chua dang ky: " + algo_id);
    const SortFunction sort = found->second;
    auto expected = a;
    std::sort(expected.begin(), expected.end());

    sort_measure::Counters counters;
    auto work = a;
    {
        sort_measure::CountingPass count(&counters);
        sort(work, seed);
    }
    Result result;
    result.ok = (work == expected);
    result.cmp = counters.cmp;
    result.assign = counters.assign;
    result.calls = counters.calls;
    result.max_depth = counters.max_depth;

    sort_measure::CountingPass disable(nullptr);
    const int repeats = a.size() <= 4000 ? 20 : 1;
    using Clock = std::chrono::steady_clock;
    Clock::duration elapsed{};
    for (int i = 0; i < repeats; ++i) {
        work = a;
        const auto start = Clock::now();
        sort(work, seed);
        elapsed += Clock::now() - start;
        if (work != expected) result.ok = false;
    }
    result.time_ms = std::chrono::duration<double, std::milli>(elapsed).count() / repeats;
    return result;
}
