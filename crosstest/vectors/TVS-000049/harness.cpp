// SPDX-License-Identifier: MIT
// Reads lines "msg sig ctx pubkey" (hex) and prints 1/0 from shrincs::Verify.
#include <crypto/shrincs.h>
#include <iostream>
#include <string>
#include <vector>
static std::vector<unsigned char> Hex(const std::string& s) {
    std::vector<unsigned char> v;
    for (size_t i = 0; i + 1 < s.size(); i += 2) v.push_back(std::stoi(s.substr(i, 2), nullptr, 16));
    return v;
}
int main() {
    std::string m, s, c, p;
    while (std::cin >> m >> s >> c >> p) {
        auto M = Hex(m == "-" ? "" : m), S = Hex(s == "-" ? "" : s), C = Hex(c == "-" ? "" : c), P = Hex(p == "-" ? "" : p);
        std::cout << (shrincs::Verify(M, S, C, P) ? 1 : 0) << "\n";
    }
}
