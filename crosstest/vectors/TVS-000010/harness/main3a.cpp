// Module 3a node harness (TASK-000439..442: xmss_sign, xmss_pubkey_from_sig, hypertree_sign, hypertree_verify).
// Runs the SHRINCSNET node verifier code (src/crypto/shrincs.cpp at d8b78453, compiled as is, asserts ON) on the
// probe lines in the file named by argv[1] (default probes3a.txt). Output: <id>|<op>|node|<observed>.
//
//  - xmsspkfromsig calls the node's own internal shrincs::xmss_pubkey_from_sig (cpp:202).
//  - htverify calls the node's own internal shrincs::hypertree_verify (cpp:214).
//  - xmsssign and htsign have no node counterpart: the node is verify-only (src/crypto/shrincs.h:19). Nothing is
//    assembled for them.
// Both functions are in the anonymous namespace; they are reachable here only because this file #includes
// shrincs.cpp. Each probe runs in a forked child so an assert abort is reported (with the assert text the child
// printed to stderr), not fatal. A message that is not 16 bytes is refused as "not expressible" (the node takes a
// Node = std::array<unsigned char, 16>); the old to_node() helper, which zero-pads or truncates, is NOT used.
// pk_seed, the signature and sl_root are passed as spans of whatever length the probe gives, so the node's own
// checks (cpp:114, cpp:204, cpp:216, cpp:222) decide.
#include "src/crypto/shrincs.cpp"
#include <cstdio>
#include <fstream>
#include <optional>
#include <string>
#include <vector>
#include <sys/wait.h>
#include <unistd.h>

static std::optional<std::vector<unsigned char>> unhex(const std::string& s) {
    if (s.size() % 2) return std::nullopt;
    std::vector<unsigned char> v;
    for (size_t i = 0; i < s.size(); i += 2) {
        auto d = [](char c) -> int {
            if (c >= '0' && c <= '9') return c - '0';
            if (c >= 'a' && c <= 'f') return c - 'a' + 10;
            if (c >= 'A' && c <= 'F') return c - 'A' + 10;
            return -1;
        };
        int hi = d(s[i]), lo = d(s[i + 1]);
        if (hi < 0 || lo < 0) return std::nullopt;
        v.push_back((unsigned char)(hi * 16 + lo));
    }
    return v;
}
static std::string hex(const unsigned char* p, size_t n) {
    static const char* d = "0123456789abcdef"; std::string r;
    for (size_t i = 0; i < n; ++i) { r += d[p[i] >> 4]; r += d[p[i] & 15]; }
    return r;
}
static std::string oneline(std::string s) {
    for (auto& c : s) if (c == '\n' || c == '\r' || c == '|') c = (c == '|') ? '/' : ' ';
    while (!s.empty() && s.back() == ' ') s.pop_back();
    return s;
}
// Runs f in a forked child. stdout of the result goes through one pipe, the child's stderr through another, so an
// assert's own message (file:line and expression) is reported with the abort.
template <typename F> static std::string child(F f) {
    fflush(stdout); fflush(stderr);
    int p[2], e[2];
    if (pipe(p) || pipe(e)) return "harness error: pipe failed";
    pid_t pid = fork();
    if (pid == 0) {
        close(p[0]); close(e[0]); dup2(e[1], 2);
        std::string r = f();
        (void)!write(p[1], r.data(), r.size());
        _exit(0);
    }
    close(p[1]); close(e[1]);
    std::string r, err; char buf[4096]; ssize_t n;
    while ((n = read(p[0], buf, sizeof buf)) > 0) r.append(buf, n);
    while ((n = read(e[0], buf, sizeof buf)) > 0) err.append(buf, n);
    close(p[0]); close(e[0]);
    int st = 0; waitpid(pid, &st, 0);
    if (WIFSIGNALED(st)) {
        std::string msg = oneline(err);
        // Keep the "src/crypto/shrincs.cpp:NNN: ... Assertion `...' failed." part; drop the long function signature.
        size_t a = msg.find("Assertion");
        static const std::string file = "src/crypto/shrincs.cpp:";
        size_t at = msg.find(file);
        std::string where;
        if (at != std::string::npos) { size_t c = msg.find(':', at + file.size()); where = msg.substr(at, c == std::string::npos ? std::string::npos : c - at); }
        return "ABORT (signal " + std::to_string(WTERMSIG(st)) + ")" + (where.empty() ? "" : " at " + where) +
               (a == std::string::npos ? (msg.empty() ? "" : ": " + msg) : ": " + msg.substr(a));
    }
    if (!WIFEXITED(st) || WEXITSTATUS(st) != 0) return "harness error: child exit " + std::to_string(st);
    return r;
}
static bool fits(const std::string& s, unsigned long long max) {
    if (s.empty() || s[0] == '-' || s[0] == '+') return false;
    try { size_t k; unsigned long long v = std::stoull(s, &k); return k == s.size() && v <= max; } catch (...) { return false; }
}

int main(int argc, char** argv) {
    const char* path = argc > 1 ? argv[1] : "probes3a.txt";
    std::ifstream in(path);
    if (!in) { fprintf(stderr, "cannot open %s\n", path); return 2; }
    std::string line; int count = 0;
    while (std::getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        std::vector<std::string> f; size_t a = 0, b;
        while ((b = line.find('|', a)) != std::string::npos) { f.push_back(line.substr(a, b - a)); a = b + 1; }
        f.push_back(line.substr(a));
        const std::string id = f[0]; const std::string op = f.size() > 1 ? f[1] : "";
        std::string r;
        if (op == "xmsssign") {
            r = "not reachable: the node is verify-only (src/crypto/shrincs.h:19); it has no xmss_sign, no PRF and no WOTS-TW signing, so nothing to call or assemble";
        } else if (op == "htsign") {
            r = "not reachable: the node is verify-only (src/crypto/shrincs.h:19); it has no hypertree_sign";
        } else if (op == "xmsspkfromsig" && f.size() == 8) {
            // keypair_index, signature, msg, pk_seed, layer, tree_address
            auto sig = unhex(f[3]), msg = unhex(f[4]), pks = unhex(f[5]);
            if (!sig || !msg || !pks) r = "bad probe: hex";
            else if (!fits(f[2], 0xffffffffULL) || !fits(f[6], 0xff) || !fits(f[7], ~0ULL))
                r = "not expressible: an integer does not fit the node's type (uint32_t keypair_index, uint8_t layer, uint64_t tree_address)";
            else if (msg->size() != 16)
                r = "not expressible: a " + std::to_string(msg->size()) + "-byte message where the node takes const Node& (std::array<unsigned char, 16>)";
            else r = child([&] {
                shrincs::Hasher h{shrincs::Bytes{*pks}};
                shrincs::Node m; std::copy_n(msg->begin(), 16, m.begin());
                shrincs::Node root = shrincs::xmss_pubkey_from_sig(h, (uint32_t)std::stoull(f[2]), shrincs::Bytes{*sig}, m,
                                                                  (uint8_t)std::stoull(f[6]), std::stoull(f[7]));
                return hex(root.data(), root.size());
            });
        } else if (op == "htverify" && f.size() == 8) {
            // msg, signature, pk_seed, tree_index, leaf_index, sl_root
            auto msg = unhex(f[2]), sig = unhex(f[3]), pks = unhex(f[4]), root = unhex(f[7]);
            if (!sig || !msg || !pks || !root) r = "bad probe: hex";
            else if (!fits(f[5], ~0ULL) || !fits(f[6], 0xffffffffULL))
                r = "not expressible: an integer does not fit the node's type (uint64_t tree_index, uint32_t leaf_index)";
            else if (msg->size() != 16)
                r = "not expressible: a " + std::to_string(msg->size()) + "-byte message where the node takes Node (std::array<unsigned char, 16>)";
            else r = child([&] {
                shrincs::Hasher h{shrincs::Bytes{*pks}};
                shrincs::Node m; std::copy_n(msg->begin(), 16, m.begin());
                bool ok = shrincs::hypertree_verify(h, m, shrincs::Bytes{*sig}, std::stoull(f[5]), (uint32_t)std::stoull(f[6]),
                                                    shrincs::Bytes{*root});
                return std::string(ok ? "true" : "false");
            });
        } else {
            r = "harness error: unknown op or wrong field count (" + std::to_string(f.size()) + " fields)";
        }
        printf("%s|%s|node|%s\n", id.c_str(), op.c_str(), r.c_str());
        ++count;
    }
    fprintf(stderr, "main3a: %d probe lines done\n", count);
    return 0;
}
