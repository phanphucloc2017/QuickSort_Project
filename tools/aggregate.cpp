// C++17. Cách chạy và quy ước đầu vào xem trong README.md và STANDARDS.md.
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>

using Key = std::tuple<std::string, std::string, int>;
constexpr int metricCount = 5;
const std::array<std::string, metricCount> names = {"time_ms", "cmp", "assign", "calls", "max_depth"};

struct Group
{
    std::set<int> repeats;
    std::array<double, metricCount> mean{}, m2{};

    void add(int rep, const std::array<double, metricCount> &values)
    {
        if (rep < 0 || rep > 4)
            throw std::runtime_error("rep phai thuoc 0..4");
        if (!repeats.insert(rep).second)
            throw std::runtime_error("Trung lan do rep");
        for (int i = 0; i < metricCount; ++i)
        {
            // Welford: cap nhat trung binh va tong binh phuong do lech.
            double delta = values[i] - mean[i];
            mean[i] += delta / repeats.size();
            m2[i] += delta * (values[i] - mean[i]);
        }
    }
};

double number(const std::string &field)
{
    size_t used;
    double value = std::stod(field, &used);
    if (used != field.size() || !std::isfinite(value) || value < 0)
        throw std::runtime_error("So khong hop le: " + field);
    return value;
}

int integer(const std::string &field)
{
    size_t used;
    int value = std::stoi(field, &used);
    if (used != field.size() || value < 0)
        throw std::runtime_error("So nguyen khong hop le: " + field);
    return value;
}

void readFile(const std::string &path, std::map<Key, Group> &groups)
{
    std::ifstream input(path);
    std::string line;
    int row = 0;
    try
    {
        if (!input)
            throw std::runtime_error("Khong mo duoc file");
        while (std::getline(input, line))
        {
            ++row;
            if (!line.empty() && line.back() == '\r')
                line.pop_back();
            if (row == 1)
            {
                if (line != "algo,datatype,n,rep,time_ms,cmp,assign,calls,max_depth,ok")
                    throw std::runtime_error("Sai tieu de CSV");
                continue;
            }
            if (line.empty())
                continue;
            std::istringstream csv(line);
            std::array<std::string, 10> fields;
            for (auto &field : fields)
                if (!std::getline(csv, field, ',') || field.empty())
                    throw std::runtime_error("Thieu gia tri");
            if (!csv.eof())
                throw std::runtime_error("Thua cot");
            if (fields[9] != "true" && fields[9] != "1")
                throw std::runtime_error("Lan do chua qua kiem thu");
            std::array<double, metricCount> values;
            for (int i = 0; i < metricCount; ++i)
                values[i] = number(fields[4 + i]);
            groups[{fields[0], fields[1], integer(fields[2])}].add(integer(fields[3]), values);
        }
        if (!row || input.bad())
            throw std::runtime_error("File rong hoac loi doc");
    }
    catch (const std::exception &e)
    {
        throw std::runtime_error(path + ":" + std::to_string(row) + " - " + e.what());
    }
}

int main(int argc, char **argv)
{
    if (argc < 3)
    {
        std::cerr << "Cach dung: aggregate summary.csv raw1.csv [raw2.csv ...]\n";
        return 1;
    }
    try
    {
        std::map<Key, Group> groups;
        for (int i = 2; i < argc; ++i)
            readFile(argv[i], groups);
        if (groups.empty())
            throw std::runtime_error("Khong co lan do");
        std::ofstream output(argv[1]);
        output.exceptions(std::ios::badbit | std::ios::failbit);
        output << "algo,datatype,n,reps";
        for (const auto &name : names)
            output << ',' << name << "_mean," << name << "_std";
        output << '\n'
               << std::setprecision(12);
        for (const auto &[key, group] : groups)
        {
            const auto &[algo, datatype, n] = key;
            size_t count = group.repeats.size();
            if (count < 5)
            {
                std::cerr << "CANH BAO: " << algo << " " << datatype << " n=" << n
                          << " co " << count << "/5 luot, thieu rep:";
                for (int rep = 0; rep < 5; ++rep)
                    if (!group.repeats.count(rep)) std::cerr << ' ' << rep;
                if (count == 1) std::cerr << " (khong tinh duoc std, de trong)";
                std::cerr << '\n';
            }
            output << algo << ',' << datatype << ',' << n << ',' << count;
            for (int i = 0; i < metricCount; ++i)
            {
                output << ',' << group.mean[i] << ',';
                if (count > 1)
                    output << std::sqrt(group.m2[i] / (count - 1));
            }
            output << '\n';
        }
        output.close();
    }
    catch (const std::exception &e)
    {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
