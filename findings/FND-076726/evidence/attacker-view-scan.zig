// MIT License. Original test harness for a stack-residue check of BP-WG/schnorr448 96710ea2.
// Not upstream code. Build and run only in a network-isolated sandbox (see results.txt).
const std = @import("std");
const capi = @import("c_api");
const Sha256 = std.crypto.hash.sha2.Sha256;
const decaf448 = @import("decaf448");

const SCAN: usize = 65536;
var snap: [SCAN]u8 = undefined; // global, not on the stack

noinline fn paint() void {
    var buf: [SCAN + 4096]u8 = undefined;
    const p: [*]volatile u8 = &buf;
    for (0..buf.len) |i| p[i] = 0xA5;
}

noinline fn doSign(sk: *const [56]u8, d: *const [32]u8, aux: *const [32]u8, out: *[112]u8) bool {
    var o: capi.Schnorr448Sig = undefined;
    const rc = capi.schnorr448_sign(&o, @ptrCast(sk), @ptrCast(d), @ptrCast(aux));
    out.* = o.bytes;
    return rc == 0;
}

fn countWindows(hay: []const u8, secret: []const u8) usize {
    // number of distinct 8-byte windows of secret that occur anywhere in hay
    var n: usize = 0;
    var off: usize = 0;
    while (off + 8 <= secret.len) : (off += 1) {
        const w = secret[off .. off + 8];
        if (std.mem.indexOf(u8, hay, w) != null) n += 1;
    }
    return n;
}

fn tagged(tag: []const u8, chunks: []const []const u8, comptime blocks: usize, out: *[blocks * 32]u8) void {
    var th: [32]u8 = undefined;
    Sha256.hash(tag, &th, .{});
    for (0..blocks) |i| {
        var h = Sha256.init(.{});
        h.update(&th);
        h.update(&th);
        for (chunks) |c| h.update(c);
        const ctr: u8 = @intCast(i);
        h.update(&.{ctr});
        h.final(out[i * 32 ..][0..32]);
    }
}

fn lcg(state: *u64) u8 {
    state.* = state.* *% 6364136223846793005 +% 1442695040888963407;
    return @truncate(state.* >> 33);
}

pub fn main() void {
    var trials: usize = 0;
    var totals: [8]usize = @splat(0);
    var full: [8]usize = @splat(0);
    var seed: u64 = 0x5eed_0448;
    const names = [_][]const u8{ "sk/x", "aux", "mask", "masked_x", "k", "ex", "k_wide112", "control_s_public" };
    while (trials < 4) : (trials += 1) {
        var sk: [56]u8 = undefined;
        for (&sk) |*b| b.* = lcg(&seed);
        sk[55] = 0; sk[54] &= 0x3f; // < 2^446 > l? make canonical-ish below l
        var d: [32]u8 = undefined;
        for (&d) |*b| b.* = lcg(&seed);
        var aux: [32]u8 = undefined;
        for (&aux) |*b| b.* = lcg(&seed);
        var sig: [112]u8 = undefined;

        paint();
        const sp = asm volatile ("mov %%rsp, %[r]"
            : [r] "=r" (-> usize),
        );
        const ok = doSign(&sk, &d, &aux, &sig);
        // copy the region just below our stack pointer into a global before any other call
        const base: [*]const volatile u8 = @ptrFromInt(sp - SCAN);
        for (0..SCAN) |i| snap[i] = base[i];
        if (!ok) @panic("sign failed");

        // recompute every named secret independently
        const x = decaf448.Scalar.fromBytesCanonical(sk) catch unreachable;
        const pk = decaf448.Element.scalarMulBase(x).encode();
        var mbuf: [64]u8 = undefined;
        tagged("decaf448/schnorr/aux", &.{&aux}, 2, &mbuf);
        const mask: [56]u8 = mbuf[0..56].*;
        var masked_x: [56]u8 = undefined;
        for (0..56) |i| masked_x[i] = sk[i] ^ mask[i];
        var kwide: [128]u8 = undefined;
        tagged("decaf448/schnorr/nonce", &.{ &masked_x, &pk, &d }, 4, &kwide);
        const k = decaf448.Scalar.fromBytesWide(kwide[0..112].*);
        const r_bytes = decaf448.Element.scalarMulBase(k).encode();
        var ewide: [128]u8 = undefined;
        tagged("decaf448/schnorr/challenge", &.{ &r_bytes, &pk, &d }, 4, &ewide);
        const e = decaf448.Scalar.fromBytesWide(ewide[0..112].*);
        const ex = e.mul(x);
        const s = k.add(ex);
        if (!std.mem.eql(u8, &s.toBytes(), sig[56..112])) @panic("model mismatch");
        if (!std.mem.eql(u8, &r_bytes, sig[0..56])) @panic("model mismatch R");
        const kb = k.toBytes();
        const exb = ex.toBytes();
        const sb = s.toBytes();
        const secrets = [_][]const u8{ &sk, &aux, &mask, &masked_x, &kb, &exb, kwide[0..112], &sb };
        // attacker view: only the stack snapshot, the public key and the signature
        {
            const Rpt = decaf448.Element.decode(sig[0..56].*) catch unreachable;
            const sS = decaf448.Scalar.fromBytesCanonical(sig[56..112].*) catch unreachable;
            const sG = decaf448.Element.scalarMulBase(sS);
            var nonce_hits: usize = 0;
            var key_hits: usize = 0;
            var off: usize = 0;
            var lm1: [56]u8 = undefined; // l - 2 exponent bytes computed below
            _ = &lm1;
            while (off + 56 <= SCAN) : (off += 4) {
                const cand = decaf448.Scalar.fromBytesCanonical(snap[off..][0..56].*) catch continue;
                if (cand.isZero()) continue;
                const cG = decaf448.Element.scalarMulBase(cand);
                if (cG.eql(Rpt)) nonce_hits += 1; // candidate is the nonce k
                if (cG.add(Rpt).eql(sG)) key_hits += 1; // candidate is e*x
            }
            std.debug.print("trial {d}: stack offsets equal to nonce k: {d}; equal to e*x: {d}\n", .{ trials, nonce_hits, key_hits });
        }
        for (secrets, 0..) |sec, j| {
            const c = countWindows(&snap, sec);
            totals[j] += c;
            full[j] += std.mem.count(u8, &snap, sec);
        }
    }
    std.debug.print("trials={d}\n", .{trials});
    for (names, 0..) |nm, j| std.debug.print("{s}: windows_found_total={d} full_copies_total={d}\n", .{ nm, totals[j], full[j] });
}
