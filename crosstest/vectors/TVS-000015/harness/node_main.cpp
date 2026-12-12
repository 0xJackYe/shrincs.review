// Module b (TASK-000443..445) node harness. Runs the SHRINCSNET node verifier code (src/crypto/shrincs.cpp at
// d8b78453, compiled as is, asserts ON) on the probes in the file named by argv[1] (probes3b.txt).
//
// The node is verify-only (src/crypto/shrincs.h:19, "Only verification is implemented"):
//  - fxmsspk   calls the node's own shrincs::{anon}::fxmss_pubkey_from_sig (cpp:318-331). It is in an anonymous
//              namespace, so this file #includes shrincs.cpp to reach it. No shim, no source change.
//  - fxmssnode has no node counterpart: the node has no fxmss_node, no secret-key PRF, no WOTS+C key generation.
//  - fxmsssign has no node counterpart: the node has no signer at all.
// Nothing is assembled in this harness.
//
// Each probe runs in a forked child. The child's stderr is sent into the result pipe, so an assert abort is reported
// together with the assert text (file:line) that fired.
//
// After the probes, lines with ids "pub-*" call the node's PUBLIC entry point shrincs::Verify on stateful signatures
// built around the 445 probe signatures, to show what the public path does with the same wrong lengths. These are
// extra lines, not generator probes.
#include "src/crypto/shrincs.cpp"
#include <cstdio>
#include <fstream>
#include <string>
#include <vector>
#include <sys/wait.h>
#include <unistd.h>

static std::vector<unsigned char> unhex(const std::string& s) {
    std::vector<unsigned char> v;
    for (size_t i = 0; i + 1 < s.size(); i += 2) v.push_back((unsigned char)std::stoi(s.substr(i, 2), nullptr, 16));
    return v;
}
static std::string hex(const unsigned char* p, size_t n) {
    static const char* d = "0123456789abcdef"; std::string r;
    for (size_t i = 0; i < n; ++i) { r += d[p[i] >> 4]; r += d[p[i] & 15]; }
    return r;
}
static std::string clean(std::string s) {
    for (auto& c : s) { if (c == '\n' || c == '\r') c = ' '; if (c == '|') c = '/'; }
    while (!s.empty() && s.back() == ' ') s.pop_back();
    return s;
}
template <typename F> static std::string child(F f) {
    fflush(stdout); fflush(stderr);
    int p[2]; if (pipe(p)) return "pipe failed";
    pid_t pid = fork();
    if (pid == 0) {
        close(p[0]);
        dup2(p[1], 2); // assert text goes into the result
        std::string r = f();
        (void)!write(p[1], r.data(), r.size());
        _exit(0);
    }
    close(p[1]); std::string r; char buf[4096]; ssize_t n;
    while ((n = read(p[0], buf, sizeof buf)) > 0) r.append(buf, n);
    close(p[0]); int st = 0; waitpid(pid, &st, 0);
    if (WIFSIGNALED(st)) return "ABORT (signal " + std::to_string(WTERMSIG(st)) + "): " + clean(r);
    if (!WIFEXITED(st) || WEXITSTATUS(st) != 0) return "CHILD EXIT " + std::to_string(WEXITSTATUS(st)) + ": " + clean(r);
    return clean(r);
}
static bool fits(const std::string& s, unsigned long long max) {
    if (s.empty() || s[0] == '-' || s[0] == '+') return false;
    try { size_t k; unsigned long long v = std::stoull(s, &k); return k == s.size() && v <= max; } catch (...) { return false; }
}

int main(int argc, char** argv) {
    const char* path = argc > 1 ? argv[1] : "probes3b.txt";
    std::ifstream in(path);
    if (!in) { fprintf(stderr, "cannot open %s\n", path); return 2; }
    std::string line;
    std::vector<std::vector<std::string>> pk_probes;
    while (std::getline(in, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) continue;
        std::vector<std::string> f; size_t a = 0, b;
        while ((b = line.find('|', a)) != std::string::npos) { f.push_back(line.substr(a, b - a)); a = b + 1; }
        f.push_back(line.substr(a));
        const std::string& id = f[0]; const std::string& op = f[1];
        std::string r;
        if (op == "fxmssnode") {
            r = "NO COUNTERPART: the node is verify-only (src/crypto/shrincs.h:19); it has no fxmss_node, no secret-key PRF "
                "and no WOTS+C key generation (shrincs.cpp has only *_pubkey_from_sig, *_verify and Verify)";
        } else if (op == "fxmsssign") {
            r = "NO COUNTERPART: the node is verify-only (src/crypto/shrincs.h:19); it has no fxmss_sign and no signer";
        } else if (op == "forsnode") {
            r = "NO COUNTERPART: the node has no fors_node (only fors_pubkey_from_sig, cpp:225-253)";
        } else if (op == "fxmsspk") {
            // <id>|fxmsspk|leaf_index|leaf_height|signature|digest|pk_seed
            if (f.size() != 7) r = "BAD PROBE LINE: " + std::to_string(f.size()) + " fields";
            else if (!fits(f[2], ~0ULL) || !fits(f[3], 0xff))
                r = "NOT EXPRESSIBLE: leaf_index must fit uint64_t and leaf_height uint8_t (cpp:318)";
            else {
                pk_probes.push_back(f);
                r = child([&] {
                    auto sig = unhex(f[4]), dig = unhex(f[5]), pk = unhex(f[6]);
                    shrincs::Hasher h{shrincs::Bytes{pk}};
                    auto root = shrincs::fxmss_pubkey_from_sig(h, std::stoull(f[2]), (uint8_t)std::stoul(f[3]),
                                                               shrincs::Bytes{sig}, shrincs::Bytes{dig});
                    if (!root) return std::string("None");
                    return "bytes len=16 hex=" + hex(root->data(), root->size());
                });
            }
        } else {
            r = "UNKNOWN OP " + op;
        }
        printf("%s|%s|node|%s\n", id.c_str(), op.c_str(), r.c_str());
    }

    // Public entry point: shrincs::Verify (cpp:335-381) on a stateful signature
    // indicator(leaf_height) || R(16 zero bytes) || leaf_index (leaf_index_size bytes, big-endian) || <probe signature>.
    // pubkey = pk_seed || 16 zero bytes || U3 root (443-u3-root). The message, ctx and R are arbitrary, so even an
    // exact-length signature verifies false; what matters is whether Verify returns (true/false) or aborts.
    const auto u3root = unhex("6b2eb9e1c51ea209d0172281939af6bf");
    for (const auto& f : pk_probes) {
        const unsigned long long idx = std::stoull(f[2]);
        const unsigned h = std::stoul(f[3]);
        std::string r = child([&] {
            auto fx = unhex(f[4]), pkseed = unhex(f[6]);
            if (pkseed.size() != 16) return std::string("skipped: pk_seed not 16 bytes");
            const unsigned depth = 255 - h;
            const size_t isz = (std::min(depth, 64u) + 7) / 8;
            std::vector<unsigned char> sig;
            sig.push_back((unsigned char)h);
            sig.insert(sig.end(), 16, 0);
            for (size_t i = 0; i < isz; ++i) sig.push_back((unsigned char)(idx >> (8 * (isz - 1 - i))));
            sig.insert(sig.end(), fx.begin(), fx.end());
            std::vector<unsigned char> pub(pkseed);
            pub.insert(pub.end(), 16, 0);
            pub.insert(pub.end(), u3root.begin(), u3root.end());
            const unsigned char msg[1]{0x61};
            bool ok = shrincs::Verify(std::span<const unsigned char>{msg, 1}, sig, std::span<const unsigned char>{}, pub);
            return "Verify returned " + std::string(ok ? "true" : "false") + " (sig " + std::to_string(sig.size()) +
                   " bytes, fxmss part " + std::to_string(fx.size()) + " bytes at h" + std::to_string(h) + ")";
        });
        printf("pub-%s|verify|node|%s\n", f[0].c_str(), r.c_str());
    }
    return 0;
}
