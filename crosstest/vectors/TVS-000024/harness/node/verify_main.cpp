// Line-protocol driver for the node verifier: calls only shrincs::Verify (src/crypto/shrincs.h:45-48) of
// shrincsnet/bitcoin-dev d8b78453. src/crypto/shrincs.cpp is compiled unchanged as its own translation unit, with
// the node's sha256.cpp and sha256_sse4.cpp (asserts on: no -DNDEBUG).
//
//   input:  pubkey message ctx signature   (hex; "-" is an empty byte string)
//   output: 1 | 0 | E (bad line) | A:<signal> (the child process died, e.g. an assert abort)
//
// Each line is verified in a forked child, so an abort is reported for that line and the run goes on.
#include <crypto/shrincs.h>

#include <cstdio>
#include <iostream>
#include <string>
#include <vector>
#include <sys/wait.h>
#include <unistd.h>

static bool unhex(const std::string& s, std::vector<unsigned char>& out)
{
    out.clear();
    if (s == "-") return true;
    if (s.size() % 2) return false;
    for (size_t i = 0; i < s.size(); i += 2) {
        int v = 0;
        for (int k = 0; k < 2; ++k) {
            const char c = s[i + k];
            v <<= 4;
            if (c >= '0' && c <= '9') v |= c - '0';
            else if (c >= 'a' && c <= 'f') v |= c - 'a' + 10;
            else if (c >= 'A' && c <= 'F') v |= c - 'A' + 10;
            else return false;
        }
        out.push_back(static_cast<unsigned char>(v));
    }
    return true;
}

int main()
{
    std::string line;
    while (std::getline(std::cin, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        std::vector<std::string> f;
        size_t a = 0, b;
        while ((b = line.find(' ', a)) != std::string::npos) { f.push_back(line.substr(a, b - a)); a = b + 1; }
        f.push_back(line.substr(a));
        std::vector<unsigned char> pk, msg, ctx, sig;
        if (f.size() != 4 || !unhex(f[0], pk) || !unhex(f[1], msg) || !unhex(f[2], ctx) || !unhex(f[3], sig)) {
            std::printf("E\n");
            std::fflush(stdout);
            continue;
        }
        std::fflush(stdout);
        const pid_t pid = fork();
        if (pid == 0) {
            const bool ok = shrincs::Verify(msg, sig, ctx, pk);
            _exit(ok ? 10 : 11);
        }
        int st = 0;
        waitpid(pid, &st, 0);
        if (WIFEXITED(st) && WEXITSTATUS(st) == 10) std::printf("1\n");
        else if (WIFEXITED(st) && WEXITSTATUS(st) == 11) std::printf("0\n");
        else if (WIFSIGNALED(st)) std::printf("A:%d\n", WTERMSIG(st));
        else std::printf("A:exit%d\n", WEXITSTATUS(st));
        std::fflush(stdout);
    }
    return 0;
}
