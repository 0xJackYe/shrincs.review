// SPDX-License-Identifier: MIT
// Clean-room consensus VerifyScript + MaySpendP2MREccLeaf harness for PIN-R4-net-node (d8b78453).

#include <crypto/sha256.h>
#include <policy/policy.h>
#include <primitives/transaction.h>
#include <script/interpreter.h>
#include <script/p2mr.h>
#include <script/script_error.h>
#include <streams.h>

#include <cstdint>
#include <iostream>
#include <optional>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {

std::vector<unsigned char> HexToBytes(const std::string& hex)
{
    if (hex.size() % 2 != 0) throw std::runtime_error("odd hex length");
    std::vector<unsigned char> out;
    out.reserve(hex.size() / 2);
    auto nib = [](char c) -> int {
        if (c >= '0' && c <= '9') return c - '0';
        if (c >= 'a' && c <= 'f') return c - 'a' + 10;
        if (c >= 'A' && c <= 'F') return c - 'A' + 10;
        return -1;
    };
    for (size_t i = 0; i < hex.size(); i += 2) {
        int hi = nib(hex[i]), lo = nib(hex[i + 1]);
        if (hi < 0 || lo < 0) throw std::runtime_error("bad hex char");
        out.push_back(static_cast<unsigned char>((hi << 4) | lo));
    }
    return out;
}

std::string JsonEscape(const std::string& s)
{
    std::string out = "\"";
    for (char c : s) {
        if (c == '"') out += "\\\"";
        else if (c == '\\') out += "\\\\";
        else out += c;
    }
    out += "\"";
    return out;
}

std::string OptErrJson(const std::optional<std::string>& err)
{
    return err ? JsonEscape(*err) : "null";
}

constexpr script_verify_flags CONSENSUS_FLAGS{
    SCRIPT_VERIFY_P2SH |
    SCRIPT_VERIFY_DERSIG |
    SCRIPT_VERIFY_CHECKLOCKTIMEVERIFY |
    SCRIPT_VERIFY_CHECKSEQUENCEVERIFY |
    SCRIPT_VERIFY_WITNESS |
    SCRIPT_VERIFY_NULLDUMMY |
    SCRIPT_VERIFY_TAPROOT
};

std::optional<std::string> RunVerify(const CTransaction& tx, const std::vector<CTxOut>& prevouts, unsigned int nIn, script_verify_flags flags)
{
    PrecomputedTransactionData txdata;
    txdata.Init(tx, std::vector<CTxOut>{prevouts});
    ScriptError serror{SCRIPT_ERR_UNKNOWN_ERROR};
    const bool ok = VerifyScript(
        tx.vin[nIn].scriptSig,
        prevouts[nIn].scriptPubKey,
        &tx.vin[nIn].scriptWitness,
        flags,
        TransactionSignatureChecker{&tx, nIn, prevouts[nIn].nValue, txdata, MissingDataBehavior::ASSERT_FAIL},
        &serror);
    if (ok != (serror == SCRIPT_ERR_OK)) {
        throw std::runtime_error("VerifyScript ok/serror mismatch");
    }
    if (ok) return std::nullopt;
    return ScriptErrorString(serror);
}

} // namespace

int main()
{
    SHA256AutoDetect();
    std::string line;
    while (std::getline(std::cin, line)) {
        if (line.empty()) continue;
        std::istringstream iss(line);
        std::string id, tx_hex, prevouts_csv, idx_str;
        if (!std::getline(iss, id, '\t') ||
            !std::getline(iss, tx_hex, '\t') ||
            !std::getline(iss, prevouts_csv, '\t') ||
            !std::getline(iss, idx_str, '\t')) {
            std::cerr << "malformed input line\n";
            return 2;
        }
        unsigned int nIn = static_cast<unsigned int>(std::stoul(idx_str));

        CMutableTransaction mtx;
        auto tx_bytes = HexToBytes(tx_hex);
        SpanReader{tx_bytes} >> TX_WITH_WITNESS(mtx);
        const CTransaction tx{mtx};

        std::vector<CTxOut> prevouts;
        std::istringstream pss(prevouts_csv);
        std::string phex;
        while (std::getline(pss, phex, ',')) {
            auto pbytes = HexToBytes(phex);
            CTxOut out;
            SpanReader{pbytes} >> out;
            prevouts.push_back(std::move(out));
        }

        auto err_consensus = RunVerify(tx, prevouts, nIn, CONSENSUS_FLAGS | SCRIPT_VERIFY_P2MR);
        auto err_standard = RunVerify(tx, prevouts, nIn, STANDARD_SCRIPT_VERIFY_FLAGS | SCRIPT_VERIFY_P2MR);
        auto err_ecc_disabled = RunVerify(tx, prevouts, nIn, CONSENSUS_FLAGS | SCRIPT_VERIFY_P2MR | SCRIPT_VERIFY_P2MR_ECC_DISABLED);
        auto err_pre_p2mr = RunVerify(tx, prevouts, nIn, CONSENSUS_FLAGS);
        bool may_ecc = MaySpendP2MREccLeaf(tx);

        std::cout << "{"
                  << "\"id\":" << JsonEscape(id) << ","
                  << "\"consensus_valid\":" << (!err_consensus ? "true" : "false") << ","
                  << "\"consensus_error\":" << OptErrJson(err_consensus) << ","
                  << "\"standard_valid\":" << (!err_standard ? "true" : "false") << ","
                  << "\"standard_error\":" << OptErrJson(err_standard) << ","
                  << "\"ecc_disabled_valid\":" << (!err_ecc_disabled ? "true" : "false") << ","
                  << "\"ecc_disabled_error\":" << OptErrJson(err_ecc_disabled) << ","
                  << "\"pre_p2mr_valid\":" << (!err_pre_p2mr ? "true" : "false") << ","
                  << "\"may_spend_ecc\":" << (may_ecc ? "true" : "false")
                  << "}\n";
    }
    return 0;
}
