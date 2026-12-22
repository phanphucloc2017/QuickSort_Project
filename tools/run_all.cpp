// MinGW/PowerShell (Linux: bỏ cờ -Wl và chạy ulimit -s 262144 trước khi đo đầy đủ).
// g++ -std=c++17 -O2 "-Wl,--stack,268435456" tools/run_all.cpp src/common.cpp src/qs1.cpp src/qs2.cpp src/qs3.cpp src/qs4.cpp src/qs5.cpp src/qs6.cpp src/ms.cpp src/hs.cpp -o run_all
#include "../src/common.h"
#include <filesystem>
#include <fstream>
#include <iomanip>
#include <iostream>
#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#elif defined(__unix__) || defined(__APPLE__)
#include <sys/resource.h>
#endif

namespace fs = std::filesystem;
void sort_MS(std::vector<int>&, unsigned);
void sort_HS(std::vector<int>&, unsigned);

struct Algorithm {
    std::string id;
    SortFunction sort;
};

const Algorithm algorithms[] = {
    {"QS1", sort_QS1}, {"QS2", sort_QS2}, {"QS3", sort_QS3},
    {"QS4", sort_QS4}, {"QS5", sort_QS5}, {"QS6", sort_QS6},
    {"MS", sort_MS}, {"HS", sort_HS}
};

std::vector<int> readInput(const fs::path& file, int n) {
    std::ifstream input(file);
    int size;
    if (!input) throw std::runtime_error("Khong mo duoc " + file.string());
    if (!(input >> size) || size != n)
        throw std::runtime_error("Sai kich thuoc: " + file.string());
    std::vector<int> a(n);
    for (int& value : a) {
        if (!(input >> value)) throw std::runtime_error("Thieu hoac sai so: " + file.string());
    }
    std::string extra;
    if (input >> extra) throw std::runtime_error("Du du lieu: " + file.string());
    return a;
}

// Chặn cấu hình stack thấp trước khi đo QS1 tăng/giảm. Đây là mức
// dự phòng cho bản -O2, không thay đổi thuật toán hoặc số phép đo.
void checkStack(int limit) {
    const auto required = static_cast<unsigned long long>(limit) * 1024;
#ifdef _WIN32
    const auto image = reinterpret_cast<const unsigned char*>(GetModuleHandleW(nullptr));
    if (!image) throw std::runtime_error("Khong doc duoc thong tin chuong trinh");
    const auto dos = reinterpret_cast<const IMAGE_DOS_HEADER*>(image);
    const auto nt = reinterpret_cast<const IMAGE_NT_HEADERS*>(image + dos->e_lfanew);
    if (nt->OptionalHeader.SizeOfStackReserve < required)
        throw std::runtime_error("Stack qua nho cho QS1. Bien dich lai voi -Wl,--stack,268435456");
#elif defined(__unix__) || defined(__APPLE__)
    struct rlimit stack{};
    if (getrlimit(RLIMIT_STACK, &stack) == 0 && stack.rlim_cur != RLIM_INFINITY &&
        stack.rlim_cur < required)
        throw std::runtime_error("Stack qua nho cho QS1. Chay ulimit -s 262144 hoac giam n.");
#else
    (void)required;
#endif
}

int main(int argc, char** argv) try {
    if (argc != 4) {
        std::cerr << "Cach dung: run_all <thu_muc_data> <thu_muc_moi> <n_lon_nhat>\n";
        return 1;
    }
    const fs::path data = argv[1], output = argv[2];
    const int sizes[] = {1000, 2000, 4000, 8000, 16000, 32000, 64000, 128000};
    int limit = 0;
    for (int n : sizes) {
        if (std::to_string(n) == argv[3]) limit = n;
    }
    if (!limit) throw std::invalid_argument("Chon 1000, 2000, 4000, ..., 128000");
    int total = 0;
    for (int n : sizes) if (n <= limit) total += 8 * 4 * 5;
    if (!fs::is_directory(data)) throw std::runtime_error("Khong tim thay thu muc data");
    // Chỉ công bố cả bộ CSV khi đã kiểm tra xong tất cả các lượt.
    const fs::path temp = output.string() + ".partial";
    if (fs::exists(output))
        throw std::runtime_error("Da co ket qua: " + output.string() + ". Chon ten moi.");
    if (fs::exists(temp))
        throw std::runtime_error("Da co " + temp.string() +
            " (dang chay hoac lan truoc bi dung). Giu nguyen va chon ten dau ra moi.");
    checkStack(limit);
    if (!fs::create_directories(temp))
        throw std::runtime_error("Khong tao duoc thu muc tam: " + temp.string());
    try {
        const char* header = "algo,datatype,n,rep,time_ms,cmp,assign,calls,max_depth,ok\n";
        std::ofstream all(temp / "raw_ALL.csv");
        all.exceptions(std::ios::failbit | std::ios::badbit);
        all << header;
        int rows = 0;
        for (const auto& algorithm : algorithms) {
            std::ofstream raw(temp / ("raw_" + algorithm.id + ".csv"));
            raw.exceptions(std::ios::failbit | std::ios::badbit);
            raw << header;
            for (std::string type : {"random", "sorted", "reversed", "dup"}) {
                for (int n : sizes) {
                    if (n > limit) break;
                    std::cout << algorithm.id << " | " << type << " | n=" << n
                              << " | da xong " << rows << "/" << total << std::endl;
                    for (int rep = 0; rep < 5; ++rep) {
                        const std::string name = type + "_" + std::to_string(n) + "_" +
                                                 std::to_string(rep) + ".txt";
                        const auto a = readInput(data / name, n);
                        const Result r = run(algorithm.sort, a, rep);
                        if (!r.ok) throw std::runtime_error(algorithm.id + " sai ket qua: " + name);
                        for (auto* out : {&raw, &all}) {
                            *out << algorithm.id << ',' << type << ',' << n << ',' << rep
                                 << ',' << std::setprecision(12) << r.time_ms << ',' << r.cmp
                                 << ',' << r.assign << ',' << r.calls << ',' << r.max_depth
                                 << ",1\n";
                        }
                        ++rows;
                    }
                }
            }
            raw.close();
            std::cout << algorithm.id << " OK\n";
        }
        all.close();
        fs::rename(temp, output);
        std::cout << "PASS: " << rows << " rows in " << (output / "raw_ALL.csv") << '\n';
    } catch (...) {
        std::error_code error;
        fs::remove_all(temp, error);
        throw;
    }
    return 0;
} catch (const std::exception& e) {
    std::cerr << e.what() << '\n';
    return 1;
}
