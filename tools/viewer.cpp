// g++ -std=c++17 -O2 tools/viewer.cpp tools/frames_tv2.cpp tools/frames_tv3.cpp -o viewer.exe
#include "frame.h"
#include <algorithm>
#include <chrono>
#include <iomanip>
#include <iostream>
#include <thread>
#ifdef _WIN32
#ifndef NOMINMAX
#define NOMINMAX
#endif
#include <windows.h>
#include <conio.h>
#else
#include <poll.h>
#include <termios.h>
#include <unistd.h>
#endif

namespace {
using Clock = std::chrono::steady_clock;

const char* names[]={"QS1 / Lomuto","QS2 / Random","QS3 / Median of three","QS4 / Middle","QS5 / Hoare","QS6 / Three-way","MS / MergeSort","HS / HeapSort"};
using Maker = std::vector<Frame>(*)(std::vector<int>);
Maker makers[]={frames_qs1,frames_qs2,frames_qs3,frames_qs4,frames_qs5,frames_qs6,frames_ms,frames_hs};
int active=6;

struct Terminal {
#ifdef _WIN32
    UINT oldPage = GetConsoleOutputCP();
    HANDLE output = GetStdHandle(STD_OUTPUT_HANDLE);
    DWORD oldMode = 0;
    bool color = GetConsoleMode(output, &oldMode) &&
                 SetConsoleMode(output, oldMode | ENABLE_VIRTUAL_TERMINAL_PROCESSING);
    Terminal() { SetConsoleOutputCP(CP_UTF8); }
    ~Terminal() {
        if (color) SetConsoleMode(output, oldMode);
        SetConsoleOutputCP(oldPage);
    }
#else
    termios original{};
    bool color = isatty(STDOUT_FILENO);
    bool changed = false;
    Terminal() {
        if (tcgetattr(STDIN_FILENO, &original) == 0) {
            auto mode = original;
            mode.c_lflag &= ~(ICANON | ECHO);
            changed = tcsetattr(STDIN_FILENO, TCSANOW, &mode) == 0;
        }
    }
    ~Terminal() {
        if (changed) tcsetattr(STDIN_FILENO, TCSANOW, &original);
    }
#endif
};

int readKey() {
#ifdef _WIN32
    if (!_kbhit()) return 0;
    int c = _getch();
    if (c == 0 || c == 224) {
        int arrow = _getch();
        if (arrow == 75) return 'a';
        if (arrow == 77) return 'd';
        return 0;
    }
#else
    pollfd input{STDIN_FILENO, POLLIN, 0};
    if (poll(&input, 1, 0) <= 0) return 0;
    unsigned char c;
    if (read(STDIN_FILENO, &c, 1) != 1) return 'q';
    if (c == 27 && poll(&input, 1, 30) > 0) {
        if (read(STDIN_FILENO, &c, 1) != 1 || c != '[') return 0;
        if (poll(&input, 1, 30) <= 0 || read(STDIN_FILENO, &c, 1) != 1) return 0;
        if (c == 'D') return 'a';
        if (c == 'C') return 'd';
        return 0;
    }
#endif
    return c;
}

void draw(const std::vector<Frame>& steps, std::size_t index, bool playing, bool color) {
    const Frame& f = steps[index];
    if (color) std::cout << "\033[2J\033[H";
    std::cout << names[active] << "     Bước " << index + 1 << " / " << steps.size()
              << (playing ? "     Đang chạy" : "     Tạm dừng") << "\n\n";
    std::cout << "   Vị trí    Giá trị     Mảng hiện tại\n";
    const auto bounds = std::minmax_element(f.a.begin(), f.a.end());
    const long long low = f.a.empty() ? 0 : std::min(0, *bounds.first);
    const long long span = f.a.empty() ? 1 : std::max(1LL, *bounds.second - low);
    // QS6 dùng pivot làm con trỏ current, có thể đạt hi + 1.
    const bool threeWay = active == 5 && f.i >= 0 && f.j >= 0;
    const int current = f.pivot < 0 ? f.j + 1 : f.pivot;
    for (int k = 0; k < static_cast<int>(f.a.size()); ++k) {
        std::string mark;
        if (k == f.pivot && (!threeWay || k <= f.j)) mark += threeWay ? 'c' : '*';
        if (k == f.i) mark += 'i';
        if (k == f.j) mark += 'j';
        int tone = (k >= f.lo && k <= f.hi) ? 96 : 90;
        if (threeWay && k >= f.lo && k <= f.hi) {
            // [lo,i) nhỏ hơn, [i,current) bằng, [current,j] chưa xét, (j,hi] lớn hơn.
            if (k < f.i) tone = 94;
            else if (k < current) tone = 92;
            else if (k <= f.j) tone = 93;
            else tone = 91;
        } else if (!threeWay) {
            if (k == f.i || k == f.j) tone = 93;
            if (k == f.pivot) tone = 91;
        }
        if (color) std::cout << "\033[" << tone << 'm';
        const int width = 1 + 32 * (f.a[k] - low) / span;
        std::cout << std::setw(3) << mark << std::setw(5) << k << std::setw(12)
                  << f.a[k] << "     " << std::string(width, '#') << '\n';
    }
    if (color) std::cout << "\033[0m";
    std::cout << "\n" << f.note << "\n\n";
    if (active == 5)
        std::cout << "QS6   i = lt   j = gt   c = đang xét   Xanh dương <   Xanh lá =   Vàng chưa xét   Đỏ >\n";
    else
        std::cout << "* Chốt    i, j Vị trí đang xét\n";
    std::cout << "1–6 QS    7 MS    8 HS\n"
              << "← Lùi    → Tiếp    Space Chạy / Dừng    R Từ đầu    Q Thoát\n" << std::flush;
}
}

int main(int argc,char** argv) {
    std::vector<int> a{4, 1, 6, 2, 5, 3};
    if (argc>1) {
        try {
            if (argc>31) throw 0;
            a.clear();
            for (int i=1;i<argc;++i) {
                std::size_t end=0;
                a.push_back(std::stoi(argv[i],&end));
                if (argv[i][end]) throw 0;
            }
        } catch (...) { std::cerr<<"Nhap toi da 30 so nguyen."; return 1; }
    }
    auto steps=makers[active](a);
    Terminal terminal;
    std::size_t index = 0;
    bool playing = false;
    const auto interval = std::chrono::milliseconds(850);
    auto next = Clock::now();
    draw(steps, index, playing, terminal.color);
    while (true) {
        const int key = readKey();
        if (key == 'q' || key == 'Q' || key == 27) break;
        if (key>='1' && key<='8') {
            active=key-'1';
            steps=makers[active](a);
            index=0;
            playing=false;
        } else if (key == ' ') {
            if (index + 1 == steps.size()) index = 0;
            playing = !playing;
            next = Clock::now() + interval;
        } else if (key == 'r' || key == 'R') {
            index = 0;
            playing = false;
        } else if (key == 'a' || key == 'A') {
            if (index > 0) --index;
            playing = false;
        } else if (key == 'd' || key == 'D' || key == 13 || key == 10 ||
                   (playing && Clock::now() >= next)) {
            if (index + 1 < steps.size()) ++index;
            if (key != 0 || index + 1 == steps.size()) playing = false;
            next = Clock::now() + interval;
        } else {
            std::this_thread::sleep_for(std::chrono::milliseconds(20));
            continue;
        }
        draw(steps, index, playing, terminal.color);
    }
    return 0;
}
