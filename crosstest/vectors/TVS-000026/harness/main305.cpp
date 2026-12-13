// TASK-000305 node harness: runs the SHRINCSNET node verifier (src/crypto/shrincs.cpp at d8b78453, compiled as is,
// asserts ON, no -DNDEBUG) on the probe lines in the file named by argv[1] (default probes305.txt).
// Output, one line per probe: <id>|<op>|node|<observed>.
//
//  - verify probes call the node's public shrincs::Verify (shrincs.h:45) with the message, signature, ctx and public
//    key exactly as given: every input of shrincs_verify is a byte string, and the node takes spans of any length.
//  - sign and keygen probes have no node counterpart: the node is verify-only (src/crypto/shrincs.h:19). Nothing is
//    assembled for them.
// Each verify runs in a forked child, so an assert abort is reported with the assert text, not fatal.
// For the sweep's sign lines, only their -verify twins are run here.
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
    v.reserve(s.size() / 2);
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
static std::string oneline(std::string s) {
    for (auto& c : s) if (c == '\n' || c == '\r' || c == '|') c = (c == '|') ? '/' : ' ';
    while (!s.empty() && s.back() == ' ') s.pop_back();
    return s;
}
// Runs f in a forked child; the result comes back through one pipe and the child's stderr through another, so an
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

int main(int argc, char** argv) {
    const char* path = argc > 1 ? argv[1] : "probes305.txt";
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
        if (op == "sign") {
            r = "no counterpart: the node is verify-only (src/crypto/shrincs.h:19)";
        } else if (op == "keygen") {
            r = "no counterpart: the node is verify-only (src/crypto/shrincs.h:19)";
        } else if (op == "verify" && f.size() == 6) {
            auto msg = unhex(f[2]), sig = unhex(f[3]), ctx = unhex(f[4]), pk = unhex(f[5]);
            if (!msg || !sig || !ctx || !pk) r = "bad probe: hex";
            else r = child([&] {
                return std::string(shrincs::Verify(*msg, *sig, *ctx, *pk) ? "true" : "false");
            });
        } else {
            r = "harness error: unknown op or wrong field count (" + std::to_string(f.size()) + " fields)";
        }
        printf("%s|%s|node|%s\n", id.c_str(), op.c_str(), r.c_str());
        ++count;
    }
    fprintf(stderr, "node: %d probes\n", count);
    return 0;
}
