// B78: which bytes do the deterministic shrincs-rs KAT failure tests corrupt?
// Own port of the AES-256-CTR seed expander described in XuJiandong/shrincs-rs @f597f79 src/rng.rs (read as data, never
// run), using only node:crypto. Validated against the C++-generated answer files (tests/SHRINCS-{B,L}_fail.rsp: the
// first record's 48-byte seed is drawn right after the C++ generator's 25 length bytes) and against the offsets that
// FND-006873 published. Then replays the byte consumption of tests/kat.rs kat_fail_suite and lists every stateless
// signature byte that corrupt_random_range(sig, 0, n + PORS_SIGN_LEN) touches, per parameter set.
// Usage: node famb-rs-corruption-plan.js <SHRINCS-B_fail.rsp> <SHRINCS-L_fail.rsp>
'use strict';
const crypto = require('crypto'), fs = require('fs');
function expander(master) { // randombytes_init(master, None): key = seed[0:32], ctr = seed[32:40] || BE32(0xFFFFFFFF) || 0^4
  const key = master.subarray(0, 32), ctr = Buffer.alloc(16); master.copy(ctr, 0, 32, 40); ctr.writeUInt32BE(0xffffffff, 8);
  let buf = Buffer.alloc(16), ptr = 16, used = 0;
  const inc = () => { for (let j = 15; j >= 0; j--) { if (ctr[j] === 0xff) ctr[j] = 0; else { ctr[j]++; break; } } };
  return { used: () => used, take(len) { const out = Buffer.alloc(len); for (let i = 0; i < len; i++) { if (ptr >= 16) { inc(); const c = crypto.createCipheriv('aes-256-ecb', key, null); c.setAutoPadding(false); buf = Buffer.concat([c.update(ctr), c.final()]); ptr = 0; } out[i] = buf[ptr++]; } used += len; return out; } };
}
const masterSeed = (prefix) => { const s = Buffer.alloc(48); Buffer.from(prefix, 'latin1').copy(s, 0); for (let i = 0; i < 40; i++) s[8 + i] = 0x10 + i; return s; };
const MASTER = { B: masterSeed('BFAIL_B\0'), L: masterSeed('LFAIL_L\0'), B32: masterSeed('LFAIL_L\0') };
const POOL = [1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 14, 16, 20, 24, 28, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256];
const n = 16;
const P = { B: { k: 6, mmax: 91, R: 32, l: 16, hp: 12, d: 2 }, L: { k: 6, mmax: 91, R: 32, l: 64, hp: 12, d: 2 }, B32: { k: 11, mmax: 111, R: 32, l: 16, hp: 8, d: 4 } };
let pass = 0, fail = 0;
const ck = (name, ok, extra = '') => { if (ok) pass++; else fail++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${extra ? '  ' + extra : ''}`); };
// 1. validation against the answer files written by the C++ generator: its stream starts with one length byte, the
//    48-byte key seed, a 48-byte alternative seed, then the message (seed at stream byte 1, message at byte 97)
const parse = (t) => t.split(/\r?\n\s*\r?\n/).filter((b) => /^count\s*=/m.test(b)).map((b) => { const r = {}; for (const line of b.split(/\r?\n/)) { const i = line.indexOf('='); if (i > 0) r[line.slice(0, i).trim()] = line.slice(i + 1).trim(); } return r; });
for (const [v, file] of [['B', process.argv[2]], ['L', process.argv[3]]]) {
  const recs = parse(fs.readFileSync(file, 'utf8')), e = expander(MASTER[v]), lens = e.take(1), seed = e.take(48), alt = e.take(48), msg0 = e.take(Number(recs[0].mlen));
  ck(`${v}: AES-256-CTR expander reproduces the answer file's seed (stream bytes 1..48) and message (bytes 97..${96 + msg0.length})`, seed.toString('hex') === recs[0].seed && msg0.toString('hex') === recs[0].msg && POOL[lens[0] % 28] === Number(recs[0].mlen), `length byte ${lens[0]} -> pool entry ${POOL[lens[0] % 28]} = mlen ${recs[0].mlen}; alternative seed ${alt.subarray(0, 4).toString('hex')}…`);
}
// 2. replay tests/kat.rs kat_fail_suite: per message 1 length byte, 48 seed bytes, mlen message bytes, 3 x 5 bytes for the
//    wrong-message corruptions (corrupt_within), 3 x 5 for the stateful corruptions (corrupt_random), 3 x 5 recorded
//    stateless draws (corrupt_random_range over [0, n + PORS_SIGN_LEN)); signing and verification draw nothing.
const plan = {};
for (const v of ['B', 'L', 'B32']) {
  const p = P[v], prefix = n + p.R + (p.k + p.mmax) * n, e = expander(MASTER[v]), draws = [];
  for (let mi = 0; mi < 5; mi++) {
    const mlen = POOL[e.take(1)[0] % POOL.length]; e.take(48); e.take(mlen); e.take(15); e.take(15);
    for (let j = 0; j < 3; j++) { const rb = e.take(5); draws.push({ mi, mlen, off: rb.readUInt32BE(0) % prefix, mask: rb[4] || 1 }); }
  }
  plan[v] = { prefix, draws };
  const field = (o) => o < n ? 'PK.sf' : o < n + p.R ? 'R' : o < n + p.R + p.k * n ? `leaf ${Math.floor((o - n - p.R) / n)}` : `slot ${Math.floor((o - n - p.R - p.k * n) / n)}`;
  console.log(`${v}: prefix [0, ${prefix}), draws: ${draws.map((d) => `${d.off}(${field(d.off)})`).join(', ')}`);
  console.log(`${v}: sum of offsets ${draws.reduce((s, d) => s + d.off, 0)}, draws in PK.sf [0,16): ${draws.filter((d) => d.off < n).length}`);
}
ck('B: first three offsets 79, 1561, 1162 and sum 15137 as published in FND-006873', plan.B.draws.slice(0, 3).map((d) => d.off).join() === '79,1561,1162' && plan.B.draws.reduce((s, d) => s + d.off, 0) === 15137);
ck('L: first three offsets 222, 764, 1421 and sum 13041 as published in FND-006873', plan.L.draws.slice(0, 3).map((d) => d.off).join() === '222,764,1421' && plan.L.draws.reduce((s, d) => s + d.off, 0) === 13041);
for (const v of ['B', 'L', 'B32']) ck(`${v}: no stateless corruption draw lands in PK.sf [0,16)`, plan[v].draws.every((d) => d.off >= n));
console.log(`Corruption plan check: ${pass} passed, ${fail} failed`);
process.exitCode = fail ? 1 : 0;
