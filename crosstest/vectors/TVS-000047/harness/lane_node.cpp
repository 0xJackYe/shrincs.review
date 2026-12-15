// SPDX-License-Identifier: MIT
// TVS-000047 C++ lane: reads "id pubkey sig msg" hex lines (msg "-" = empty) on stdin and prints
// "id <VerifySchnorr 0|1> <IsValidPubKey 0|1>". Linked against PIN-R4-net-node src/crypto/p521.cpp,
// built once with unsigned __int128 and once with __SIZEOF_INT128__ undefined (portable uint128_t class).
#include <crypto/p521.h>
#include <iostream>
#include <string>
#include <vector>

static std::vector<unsigned char> Hex(const std::string& s)
{
    std::vector<unsigned char> out;
    if (s == "-") return out;
    for (size_t i = 0; i + 1 < s.size(); i += 2) out.push_back(std::stoi(s.substr(i, 2), nullptr, 16));
    return out;
}

int main()
{
#ifdef __SIZEOF_INT128__
    std::cerr << "lane: harness compiled with __int128 available\n";
#endif
    std::string id, pk, sig, msg;
    while (std::cin >> id >> pk >> sig >> msg) {
        const auto p{Hex(pk)}, s{Hex(sig)}, m{Hex(msg)};
        std::cout << id << ' ' << p521::VerifySchnorr(m, s, p) << ' ' << p521::IsValidPubKey(p) << '\n';
    }
}
