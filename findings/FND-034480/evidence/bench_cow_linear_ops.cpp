// Clean-room C++20 microbenchmark measuring OP_IFDUP (CastToBool) and
// OP_3DUP OP_3DUP OP_EQUALVERIFY x3 (memcmp) on a copy-on-write (Option 3)
// shared_ptr stack with pointer-equality fast path and zero hash opcodes.
//
// Build & run: clang++ -O2 -std=c++20 bench_cow_linear_ops.cpp -o /tmp/bench_cow && /tmp/bench_cow

#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <memory>
#include <vector>

using valtype = std::vector<unsigned char>;

// Standard Bitcoin Script CastToBool semantics (linear scan for first non-zero byte;
// trailing 0x80 alone is negative zero -> false).
__attribute__((noinline))
static bool CastToBool(const valtype& vch) {
    for (size_t i = 0; i < vch.size(); ++i) {
        if (vch[i] != 0) {
            if (i == vch.size() - 1 && vch[i] == 0x80) return false;
            return true;
        }
    }
    return false;
}

// Copy-on-write equality with pointer-equality short-circuit (Option 3 best case).
__attribute__((noinline))
static bool CowEqual(const std::shared_ptr<valtype>& a,
                     const std::shared_ptr<valtype>& b,
                     size_t& ptr_hits) {
    if (a.get() == b.get()) {
        ptr_hits++;
        return true;
    }
    return *a == *b;
}

static void bench_ifdup(const char* label, size_t elem_size, size_t n_ops) {
    std::vector<std::shared_ptr<valtype>> stack;
    stack.push_back(std::make_shared<valtype>(elem_size, 0x00));
    size_t truthy = 0;

    auto t0 = std::chrono::steady_clock::now();
    for (size_t i = 0; i < n_ops; ++i) {
        const auto& top = stack.back(); // O(1) CoW ref, zero allocation/copy
        if (CastToBool(*top)) {
            stack.push_back(top);
            truthy++;
        }
    }
    auto t1 = std::chrono::steady_clock::now();
    assert(truthy == 0 && stack.size() == 1);
    double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    std::printf("%-30s S=%4zu N=%9zu -> %8.2f ms (%.4f GB scanned)\n",
                label, elem_size, n_ops, ms, static_cast<double>(elem_size) * n_ops / 1e9);
}

static void bench_eq3(const char* label, size_t elem_size, size_t rounds) {
    // 3 distinct witness items with identical byte contents -> 3 distinct CoW allocations
    std::vector<std::shared_ptr<valtype>> stack;
    stack.reserve(16);
    stack.push_back(std::make_shared<valtype>(elem_size, 0x42)); // A
    stack.push_back(std::make_shared<valtype>(elem_size, 0x42)); // B
    stack.push_back(std::make_shared<valtype>(elem_size, 0x42)); // C

    size_t fails = 0;
    size_t ptr_hits = 0;
    size_t max_depth = stack.size();

    auto t0 = std::chrono::steady_clock::now();
    for (size_t r = 0; r < rounds; ++r) {
        // OP_3DUP x 2 (O(1) shared_ptr reference copies): [A,B,C] -> [A,B,C,A,B,C,A,B,C]
        for (int d = 0; d < 2; ++d) {
            size_t sz = stack.size();
            stack.push_back(stack[sz - 3]);
            stack.push_back(stack[sz - 2]);
            stack.push_back(stack[sz - 1]);
        }
        if (stack.size() > max_depth) max_depth = stack.size();
        // OP_EQUALVERIFY x 3: compares (B,C), (C,A), (A,B) -> all distinct pointers!
        for (int c = 0; c < 3; ++c) {
            auto v2 = std::move(stack.back());
            stack.pop_back();
            auto v1 = std::move(stack.back());
            stack.pop_back();
            if (!CowEqual(v1, v2, ptr_hits)) fails++;
        }
    }
    auto t1 = std::chrono::steady_clock::now();
    assert(fails == 0 && ptr_hits == 0 && stack.size() == 3 && max_depth == 9);
    double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
    size_t cmps = rounds * 3;
    std::printf("%-30s S=%4zu cmps=%7zu -> %8.2f ms (%.4f GB cmp, %.4f GB read, ptr_hits=%zu)\n",
                label, elem_size, cmps, ms,
                static_cast<double>(elem_size) * cmps / 1e9,
                2.0 * static_cast<double>(elem_size) * cmps / 1e9,
                ptr_hits);
}

int main() {
    std::printf("=== 400,000 WU standard tx ===\n");
    bench_ifdup("OP_IFDUP (0xc0 520B)", 520, 399057);
    bench_ifdup("OP_IFDUP (0xc2 6000B)", 6000, 393577);
    bench_eq3("OP_3DUPx2+EQVx3 (0xc0 520B)", 520, 79602);
    bench_eq3("OP_3DUPx2+EQVx3 (0xc2 6000B)", 6000, 76314);

    std::printf("\n=== 3,999,000 WU single-tx block ===\n");
    bench_ifdup("OP_IFDUP (0xc0 520B)", 520, 3998057);
    bench_ifdup("OP_IFDUP (0xc2 6000B)", 6000, 3992577);
    bench_eq3("OP_3DUPx2+EQVx3 (0xc0 520B)", 520, 799402);
    bench_eq3("OP_3DUPx2+EQVx3 (0xc2 6000B)", 6000, 796114);
    return 0;
}
