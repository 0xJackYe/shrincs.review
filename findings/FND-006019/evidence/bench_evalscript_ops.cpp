// Standalone microbenchmark mirroring EvalScript stack-op semantics from
// shrincsnet/bitcoin-dev@52785a92f5cbfa7af4be66354b151d7717b0b38f src/script/interpreter.cpp.
// Build: clang++ -O2 -std=c++20 bench_evalscript_ops.cpp -o bench_evalscript_ops
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <vector>

using valtype = std::vector<unsigned char>;

static bool CastToBool(const valtype& vch) {
    for (unsigned int i = 0; i < vch.size(); i++) {
        if (vch[i] != 0) {
            if (i == vch.size() - 1 && vch[i] == 0x80) return false;
            return true;
        }
    }
    return false;
}

static inline valtype& stacktop(std::vector<valtype>& s, int i) {
    return s.at(size_t(int64_t(s.size()) + int64_t{i}));
}

__attribute__((noinline))
static size_t run_altstack(size_t elem_size, size_t ops, bool use_move) {
    std::vector<valtype> stack, altstack;
    stack.emplace_back(elem_size, 0x42);
    for (size_t i = 0; i < ops; i += 2) {
        if (use_move) {
            altstack.push_back(std::move(stacktop(stack, -1)));
            stack.pop_back();
            stack.push_back(std::move(stacktop(altstack, -1)));
            altstack.pop_back();
        } else {
            altstack.push_back(stacktop(stack, -1));
            stack.pop_back();
            stack.push_back(stacktop(altstack, -1));
            altstack.pop_back();
        }
    }
    return stack.back().size() + stack.back()[0];
}

__attribute__((noinline))
static size_t run_ifdup_zero(size_t elem_size, size_t ops) {
    std::vector<valtype> stack;
    stack.emplace_back(elem_size, 0x00);
    size_t sink = 0;
    for (size_t i = 0; i < ops; ++i) {
        valtype vch = stacktop(stack, -1);
        if (CastToBool(vch)) {
            sink += 1;
            stack.push_back(vch);
        }
    }
    return sink + stack.back().size();
}

__attribute__((noinline))
static size_t run_roll0(size_t elem_size, size_t pairs, bool use_move) {
    std::vector<valtype> stack;
    stack.emplace_back(elem_size, 0x42);
    for (size_t i = 0; i < pairs; ++i) {
        int n = 0;
        if (use_move) {
            valtype vch = std::move(stacktop(stack, -n - 1));
            stack.erase(stack.end() - n - 1);
            stack.push_back(std::move(vch));
        } else {
            valtype vch = stacktop(stack, -n - 1);
            stack.erase(stack.end() - n - 1);
            stack.push_back(vch);
        }
    }
    return stack.back().size() + stack.back()[0];
}

__attribute__((noinline))
static size_t run_2rot(size_t elem_size, size_t ops, bool use_move) {
    std::vector<valtype> stack;
    for (int k = 0; k < 6; ++k) stack.emplace_back(elem_size, static_cast<unsigned char>(k + 1));
    for (size_t i = 0; i < ops; ++i) {
        if (use_move) {
            valtype vch1 = std::move(stacktop(stack, -6));
            valtype vch2 = std::move(stacktop(stack, -5));
            stack.erase(stack.end() - 6, stack.end() - 4);
            stack.push_back(std::move(vch1));
            stack.push_back(std::move(vch2));
        } else {
            valtype vch1 = stacktop(stack, -6);
            valtype vch2 = stacktop(stack, -5);
            stack.erase(stack.end() - 6, stack.end() - 4);
            stack.push_back(vch1);
            stack.push_back(vch2);
        }
    }
    return stack.back().size() + stack.back()[0];
}

template <typename F>
static double time_sec(F&& fn) {
    auto t0 = std::chrono::steady_clock::now();
    volatile size_t r = fn();
    (void)r;
    auto t1 = std::chrono::steady_clock::now();
    return std::chrono::duration<double>(t1 - t0).count();
}

int main() {
    const size_t S = 1999301, N_1PCT = 20000, S6 = 333214;
    double t_alt_copy = time_sec([&] { return run_altstack(S, N_1PCT, false); });
    double t_alt_move = time_sec([&] { return run_altstack(S, N_1PCT, true); });
    double t_ifdup    = time_sec([&] { return run_ifdup_zero(S, N_1PCT); });
    double t_roll_cp  = time_sec([&] { return run_roll0(S, N_1PCT / 2, false); });
    double t_roll_mv  = time_sec([&] { return run_roll0(S, N_1PCT / 2, true); });
    double t_2rot_cp  = time_sec([&] { return run_2rot(S6, N_1PCT, false); });
    double t_2rot_mv  = time_sec([&] { return run_2rot(S6, N_1PCT, true); });
    double b_ifdup_520  = time_sec([] { return run_ifdup_zero(520, 3998000); });
    double b_alt_520    = time_sec([] { return run_altstack(520, 3998000, false); });
    double b_ifdup_6000 = time_sec([] { return run_ifdup_zero(6000, 3992000); });
    double s_ifdup_5778 = time_sec([] { return run_ifdup_zero(5778, 393700); });
    double s_ifdup_80   = time_sec([] { return run_ifdup_zero(80, 399500); });
    double s_2rot_5778  = time_sec([] { return run_2rot(5778, 364800, false); });
    double s_2rot_80    = time_sec([] { return run_2rot(80, 399000, false); });

    std::printf("1%% block (20,000 ops, S=1,999,301B / 6x333,214B):\n");
    std::printf("  OP_IFDUP (all-zero)            : %.3fs (full block ext: %.1fs)\n", t_ifdup, t_ifdup * (1999302.0 / N_1PCT));
    std::printf("  OP_TOALTSTACK/FROMALTSTACK copy: %.3fs (full block ext: %.1fs) vs move: %.6fs\n", t_alt_copy, t_alt_copy * (1999302.0 / N_1PCT), t_alt_move);
    std::printf("  OP_0 OP_ROLL copy              : %.3fs (full block ext: %.1fs) vs move: %.6fs\n", t_roll_cp, t_roll_cp * (999651.0 / (N_1PCT / 2)), t_roll_mv);
    std::printf("  OP_2ROT copy                   : %.3fs (full block ext: %.1fs) vs move: %.6fs\n", t_2rot_cp, t_2rot_cp * (1999289.0 / N_1PCT), t_2rot_mv);
    std::printf("Full-block baselines: 520B OP_IFDUP=%.3fs, 520B altstack=%.3fs, 6000B OP_IFDUP=%.3fs\n", b_ifdup_520, b_alt_520, b_ifdup_6000);
    std::printf("Full standard mempool tx (400k WU): 5778B OP_IFDUP=%.3fs (80B=%.4fs), 5778B OP_2ROT=%.3fs (80B=%.4fs)\n", s_ifdup_5778, s_ifdup_80, s_2rot_5778, s_2rot_80);
    return 0;
}
