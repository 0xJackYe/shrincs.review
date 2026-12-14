// B77: recompute the Family-B negative KATs of shrincs-rs (XuJiandong/shrincs-rs @f597f79 tests/SHRINCS-{B,L}_fail.rsp,
// read as data) with the own spec-text library lib/famb.js. Per record: the original (msg, pk, sig) must verify, the
// corrupted variant must be rejected, and the stated corruption (byte, mask) must match the file. Also classifies which
// signature field each corrupted byte hits. Usage: node famb-fail-kats.js <SHRINCS-B_fail.rsp> <SHRINCS-L_fail.rsp>
'use strict';
const fs = require('fs');
const F = require('./famb.js');
const SL = { digestLen: 32, blkBytes: 4, earlyBreak: true }; // the reading that the pass KATs need (B67)
const n = F.n, B = (h) => Buffer.from(h, 'hex');
let pass = 0, fail = 0;
const ck = (name, ok, extra = '') => { if (ok) pass++; else fail++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${extra ? '  ' + extra : ''}`); };
function parse(txt) {
  return txt.split(/\r?\n\s*\r?\n/).filter((b) => /^count\s*=/m.test(b)).map((b) => {
    const r = {}; for (const line of b.split(/\r?\n/)) { const i = line.indexOf('='); if (i < 0 || line.startsWith('#')) continue; r[line.slice(0, i).trim()] = line.slice(i + 1).trim(); } return r; });
}
function field(p, path, sig, byte, auth) { // which part of the wire format holds byte
  if (path === 'stateful') { const parts = [['PK.sl', n], ['R', p.R], ['counter', p.c], ['WOTS chains', p.l * n]]; let off = 0;
    for (const [nm, len] of parts) { if (byte < off + len) return nm === 'WOTS chains' ? `WOTS chain ${Math.floor((byte - off) / n)}` : nm; off += len; } return `auth node ${Math.floor((byte - off) / n)}`; }
  let off = 0; if (byte < n) return 'PK.sf'; off = n;
  if (byte < off + p.R) return 'PORS R'; off += p.R;
  if (byte < off + p.k * n) return `PORS leaf ${Math.floor((byte - off) / n)}`; off += p.k * n;
  if (byte < off + p.mmax * n) { const slot = Math.floor((byte - off) / n); return slot < auth ? `PORS auth node ${slot} of ${auth}` : `PORS padding slot ${slot} (|A| = ${auth})`; } off += p.mmax * n;
  const xs = p.R + p.c + p.l * n + p.hp * n, layer = Math.floor((byte - off) / xs), o = (byte - off) % xs;
  return `HT layer ${layer} ` + (o < p.R ? 'R (not authenticated, FND-003662)' : o < p.R + p.c ? 'counter' : o < p.R + p.c + p.l * n ? 'chain' : 'auth');
}
const verify = (p, path, m, sig, pk) => path === 'stateful' ? F.verifyStateful(p, m, sig, pk) : F.verifyStateless(p, m, sig, pk, SL);
for (const [name, file] of [['B', process.argv[2]], ['L', process.argv[3]]]) {
  const p = F.PARAMS[name], recs = parse(fs.readFileSync(file, 'utf8'));
  console.log(`== SHRINCS-${name}: ${recs.length} records`);
  for (const r of recs) {
    const lab = r.label, tag = `${name}#${r.count} ${lab.replace(/^SHRINCS-[BL] /, '')}`;
    const path = /stateless/.test(lab) && !/cross-type/.test(lab) ? 'stateless' : /cross-type/.test(lab) ? 'stateless' : 'stateful';
    ck(`${tag}: result field says Fail`, r.result === 'Fail');
    if (r.sig === 'N/A') { console.log(`  ${tag}: no signature (sign call refused), nothing to verify`); continue; }
    const msg = B(r.msg), pk = B(r.pk), sig = B(r.sig);
    ck(`${tag}: mlen ${r.mlen} and siglen ${r.siglen} match the data`, msg.length === Number(r.mlen) && sig.length === Number(r.siglen));
    const v0 = verify(p, path, msg, sig, pk);
    ck(`${tag}: original signature verifies (${path})`, v0.ok, v0.ok ? (path === 'stateful' ? `q ${v0.q}` : `|A| ${v0.info.auth}`) : v0.why);
    const auth = v0.info ? v0.info.auth : 0;
    const key = Object.keys(r).find((k) => /corrupted/.test(k)), cor = B(r[key]);
    if (/wrong-msg/.test(lab)) {
      const [, by, mk] = lab.match(/byte=(\d+) mask=0x([0-9a-f]+)/); const exp = Buffer.from(msg); exp[+by] ^= parseInt(mk, 16);
      ck(`${tag}: corrupted msg = msg with byte ${by} xor 0x${mk}`, exp.equals(cor));
      const v = verify(p, path, cor, sig, pk); ck(`${tag}: rejected`, !v.ok, v.why);
    } else if (/wrong-pk/.test(lab)) {
      ck(`${tag}: corrupted pk differs in ${[...pk].filter((x, i) => x !== cor[i]).length} of 32 bytes (PK.seed ${pk.subarray(0, n).equals(cor.subarray(0, n)) ? 'kept' : 'changed'})`, !pk.equals(cor));
      const v = verify(p, path, msg, sig, cor); ck(`${tag}: rejected`, !v.ok, v.why);
    } else if (/corrupted-sig/.test(lab)) {
      const [, by, mk] = lab.match(/byte=(\d+) mask=0x([0-9a-f]+)/); const exp = Buffer.from(sig); exp[+by] ^= parseInt(mk, 16);
      ck(`${tag}: corrupted sig = sig with byte ${by} xor 0x${mk}; hits ${field(p, path, sig, +by, auth)}`, exp.equals(cor));
      const v = verify(p, path, msg, cor, pk); ck(`${tag}: rejected`, !v.ok, v.why);
    } else if (/cross-type/.test(lab)) {
      ck(`${tag}: stateless signature truncated to MAX_SF_SIZE = ${cor.length} B (n + R + c + l n + hsf n = ${n + p.R + p.c + p.l * n + p.hsf * n})`, cor.equals(sig.subarray(0, cor.length)) && cor.length === n + p.R + p.c + p.l * n + p.hsf * n);
      const v = F.verifyStateful(p, msg, cor, pk); ck(`${tag}: rejected by the stateful verifier`, !v.ok, v.why);
    } else ck(`${tag}: unknown kind`, false);
  }
}
console.log(`Family-B fail KATs: ${pass} passed, ${fail} failed`);
process.exitCode = fail ? 1 : 0;
