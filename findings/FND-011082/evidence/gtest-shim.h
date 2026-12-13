// Minimal stand-in for the three GoogleTest macros famB-cpp's tests use.
#pragma once
#include <cstdio>
#include <functional>
#include <vector>
#include <string>
struct ShimTest { const char* name; std::function<void()> fn; };
inline std::vector<ShimTest>& shim_tests() { static std::vector<ShimTest> v; return v; }
inline int& shim_fail() { static int f = 0; return f; }
struct ShimReg { ShimReg(const char* n, std::function<void()> f) { shim_tests().push_back({n, f}); } };
#define TEST(a, b) static void a##_##b(); static ShimReg reg_##a##_##b(#a "." #b, a##_##b); static void a##_##b()
#define EXPECT_TRUE(c) do { if (!(c)) { std::printf("  EXPECT_TRUE failed: %s (%s:%d)\n", #c, __FILE__, __LINE__); shim_fail()++; } } while (0)
#define EXPECT_EQ(a, b) do { if (!((a) == (b))) { std::printf("  EXPECT_EQ failed: %s == %s (%s:%d)\n", #a, #b, __FILE__, __LINE__); shim_fail()++; } } while (0)
namespace testing { inline void InitGoogleTest(int*, char**) {} }
inline int shim_run_all() {
    int failed_tests = 0;
    for (auto& t : shim_tests()) {
        int before = shim_fail();
        t.fn();
        bool ok = shim_fail() == before;
        if (!ok) failed_tests++;
        std::printf("%s %s\n", ok ? "PASS" : "FAIL", t.name);
    }
    std::printf("RESULT passed=%zu failed=%d\n", shim_tests().size() - failed_tests, failed_tests);
    return failed_tests ? 1 : 0;
}
#define RUN_ALL_TESTS() shim_run_all()
