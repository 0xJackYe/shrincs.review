// SPDX-License-Identifier: MIT
//
// Clean-room C++20 differential harness for PIN-R4-net-node (d8b78453).
// Includes unmodified src/crypto/shrincs.cpp from shrincsnet/bitcoin-dev
// verbatim so both internal wots_c_pubkey_from_sig and public shrincs::Verify
// are tested directly against the exact pinned node implementation.
//
// Stdin commands:
//   RECOVER <sig:1028h> <digest:64h> <pk_seed:32h> <node_height:u8> <node_index:u64>
//   VERIFY  <msg:hex|-> <sig:hex|-> <ctx:hex|-> <pubkey:96h>

#include <crypto/shrincs.cpp>

#include <cstdint>
#include <cstdio>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace {

int HexNibble(char c)
{
    if (c >= '0' && c <= '9') return c - '0';
    if (c >= 'a' && c <= 'f') return c - 'a' + 10;
    if (c >= 'A' && c <= 'F') return c - 'A' + 10;
    return -1;
}

bool ParseHex(const std::string& hex, std::vector<unsigned char>& out)
{
    out.clear();
    if (hex == "-") return true;
    if (hex.size() % 2 != 0) return false;
    out.resize(hex.size() / 2);
    for (size_t i = 0; i < out.size(); ++i) {
        int hi = HexNibble(hex[2 * i]);
        int lo = HexNibble(hex[2 * i + 1]);
        if (hi < 0 || lo < 0) return false;
        out[i] = static_cast<unsigned char>((hi << 4) | lo);
    }
    return true;
}

std::string ToHex(std::span<const unsigned char> data)
{
    static constexpr char lut[] = "0123456789abcdef";
    std::string s;
    s.reserve(data.size() * 2);
    for (unsigned char b : data) {
        s.push_back(lut[b >> 4]);
        s.push_back(lut[b & 0x0f]);
    }
    return s;
}

} // namespace

int main()
{
    std::string line;
    while (std::getline(std::cin, line)) {
        std::istringstream iss(line);
        std::string cmd;
        if (!(iss >> cmd)) continue;

        if (cmd == "RECOVER") {
            std::string sig_hex, dig_hex, pk_hex;
            unsigned h = 0;
            uint64_t idx = 0;
            if (!(iss >> sig_hex >> dig_hex >> pk_hex >> h >> idx)) {
                std::cerr << "parse error on RECOVER\n";
                return 2;
            }
            std::vector<unsigned char> sig, dig, pk_seed;
            if (!ParseHex(sig_hex, sig) || !ParseHex(dig_hex, dig) || !ParseHex(pk_hex, pk_seed)) {
                std::cerr << "hex error on RECOVER\n";
                return 2;
            }
            shrincs::Hasher hasher{pk_seed};
            auto pk = shrincs::wots_c_pubkey_from_sig(hasher, sig, dig, static_cast<uint8_t>(h), idx);
            if (pk) {
                std::cout << "OK " << ToHex(*pk) << "\n";
            } else {
                std::cout << "ERR -1\n";
            }
        } else if (cmd == "VERIFY") {
            std::string msg_hex, sig_hex, ctx_hex, pk_hex;
            if (!(iss >> msg_hex >> sig_hex >> ctx_hex >> pk_hex)) {
                std::cerr << "parse error on VERIFY\n";
                return 2;
            }
            std::vector<unsigned char> msg, sig, ctx, pk;
            if (!ParseHex(msg_hex, msg) || !ParseHex(sig_hex, sig) ||
                !ParseHex(ctx_hex, ctx) || !ParseHex(pk_hex, pk)) {
                std::cerr << "hex error on VERIFY\n";
                return 2;
            }
            bool ok = shrincs::Verify(msg, sig, ctx, pk);
            std::cout << (ok ? "TRUE\n" : "FALSE\n");
        } else {
            std::cerr << "unknown cmd: " << cmd << "\n";
            return 2;
        }
    }
    return 0;
}
