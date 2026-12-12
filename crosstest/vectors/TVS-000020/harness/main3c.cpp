// Runs the SHRINCSNET node verifier code (src/crypto/shrincs.cpp at d8b78453, compiled as is, asserts on) on the
// probes in probes3c.txt (gen3c, TASK-000446..450; module c is 447..450). The node is verify-only.
//   verify     -> the node's public shrincs::Verify (h:45-48, cpp:335-381)
//   fxmsspk    -> the node's internal fxmss_pubkey_from_sig (cpp:318-331), reached through the #include below
//   slhverify  -> the node's internal slh_dsa_verify (cpp:262-293)
//   htverify   -> the node's internal hypertree_verify (cpp:214-223)
//   keygen, leafsel, sign, signnone, signrand, signsk, slhsign, fxmssnode, forsnode -> no node counterpart (it has no
//   key generation, no leaf selection, no signer, no fxmss_node and no FORS key generation); a line says so.
// Nothing is assembled in this harness. Each call runs in a forked child, so an assert abort is reported, not fatal.
// Output: <id>|<op>|node|<observed>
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
template <typename F> static std::string child(F f) {
    fflush(stdout); fflush(stderr);
    int p[2]; if (pipe(p)) return "pipe failed";
    pid_t pid = fork();
    if (pid == 0) { close(p[0]); std::string r = f(); (void)!write(p[1], r.data(), r.size()); _exit(0); }
    close(p[1]); std::string r; char buf[4096]; ssize_t n;
    while ((n = read(p[0], buf, sizeof buf)) > 0) r.append(buf, n);
    close(p[0]); int st = 0; waitpid(pid, &st, 0);
    if (WIFSIGNALED(st)) return "ABORT (signal " + std::to_string(WTERMSIG(st)) + ", assert; message on stderr)";
    if (WIFEXITED(st) && WEXITSTATUS(st) != 0) return "child exit " + std::to_string(WEXITSTATUS(st));
    return r;
}
static bool fits(const std::string& s, unsigned long long max) {
    try { size_t k; unsigned long long v = std::stoull(s, &k); return k == s.size() && v <= max && s[0] != '-'; } catch (...) { return false; }
}

int main(int argc, char** argv) {
    const char* path = argc > 1 ? argv[1] : "probes3c.txt";
    std::ifstream in(path);
    if (!in) { fprintf(stderr, "cannot open %s\n", path); return 2; }
    std::string line; int n = 0;
    while (std::getline(in, line)) {
        if (line.empty()) continue;
        std::vector<std::string> f; size_t a = 0, b;
        while ((b = line.find('|', a)) != std::string::npos) { f.push_back(line.substr(a, b - a)); a = b + 1; }
        f.push_back(line.substr(a));
        const std::string& id = f[0]; const std::string& op = f[1];
        std::string r;
        if (op == "verify") {
            // verify|msg|sig|ctx|pk|<R1 true/false>
            r = child([&] {
                auto m = unhex(f[2]), s = unhex(f[3]), c = unhex(f[4]), k = unhex(f[5]);
                return std::string(shrincs::Verify(m, s, c, k) ? "true" : "false");
            });
        } else if (op == "fxmsspk") {
            // fxmsspk|leaf_index|leaf_height|fxmss_sig|message_digest|pk_seed
            if (!fits(f[2], ~0ULL) || !fits(f[3], 0xff)) r = "not expressible: an index or height does not fit uint64_t / uint8_t";
            else r = "internal fxmss_pubkey_from_sig (cpp:318): " + child([&] {
                auto sig = unhex(f[4]), md = unhex(f[5]), pks = unhex(f[6]);
                shrincs::Hasher h{shrincs::Bytes{pks}};
                auto root = shrincs::fxmss_pubkey_from_sig(h, std::stoull(f[2]), (uint8_t)std::stoul(f[3]), shrincs::Bytes{sig}, shrincs::Bytes{md});
                return root ? hex(root->data(), root->size()) : std::string("nullopt (WOTS+C counter not constant-sum)");
            });
        } else if (op == "slhverify") {
            // slhverify|sf_root|msg|sphx_sig (no indicator)|ctx|pk_seed|sl_root
            r = "internal slh_dsa_verify (cpp:262): " + child([&] {
                auto sf = unhex(f[2]), m = unhex(f[3]), s = unhex(f[4]), c = unhex(f[5]), pks = unhex(f[6]), sl = unhex(f[7]);
                shrincs::Hasher h{shrincs::Bytes{pks}};
                return std::string(shrincs::slh_dsa_verify(h, sf, m, s, c, pks, sl) ? "true" : "false");
            });
        } else if (op == "htverify") {
            // htverify|msg (16 bytes)|hypertree_sig|pk_seed|tree_index|leaf_index|sl_root
            if (!fits(f[5], ~0ULL) || !fits(f[6], 0xffffffffULL)) r = "not expressible: tree_index or leaf_index does not fit uint64_t / uint32_t";
            else r = "internal hypertree_verify (cpp:214): " + child([&] {
                auto m = unhex(f[2]), s = unhex(f[3]), pks = unhex(f[4]), sl = unhex(f[7]);
                if (m.size() != shrincs::N) return std::string("not expressible: message is not 16 bytes");
                shrincs::Node msg{}; std::copy_n(m.begin(), shrincs::N, msg.begin());
                shrincs::Hasher h{shrincs::Bytes{pks}};
                return std::string(shrincs::hypertree_verify(h, msg, shrincs::Bytes{s}, std::stoull(f[5]), (uint32_t)std::stoul(f[6]), shrincs::Bytes{sl}) ? "true" : "false");
            });
        } else if (op == "keygen") {
            r = "no counterpart: the node is verify-only (src/crypto/shrincs.h:19), it has no key generation";
        } else if (op == "leafsel") {
            r = "no counterpart: the node has no shrincs_sf_leaf_select (verify-only; it reads leaf height and index from the signature)";
        } else if (op == "sign" || op == "signnone" || op == "signrand" || op == "signsk") {
            r = "no counterpart: the node is verify-only (src/crypto/shrincs.h:19), it has no signer";
        } else if (op == "slhsign") {
            r = "no counterpart: the node has no slh_dsa_sign (verify-only)";
        } else if (op == "fxmssnode") {
            r = "no counterpart: the node has no fxmss_node (verify-only, no tree generation)";
        } else if (op == "forsnode") {
            r = "no counterpart: the node has no fors_node and no FORS key generation (no SL_FORS_PRF type, cpp:58-67)";
        } else {
            r = "unknown op";
        }
        printf("%s|%s|node|%s\n", id.c_str(), op.c_str(), r.c_str());
        ++n;
    }
    fprintf(stderr, "probes read: %d\n", n);
    return 0;
}
