// B79 evidence: the regression test that the shrincs-rs suites lack. Take the valid stateless signature of each shipped
// answer file (XuJiandong/shrincs-rs @f597f79 tests/SHRINCS-{B,L}_pass.rsp, read as data), change one byte of the
// embedded PK.sf (signature byte 0) or of the top hypertree layer's authentication path (last signature byte), keep
// message and public key. The own spec-text verifier (lib/famb.js) refuses both only at the final PK.root comparison;
// without that step it accepts both. For contrast, the shipped failure records are refused earlier (famb-fail-kats.js).
// Usage: node famb-sf-flip.js <SHRINCS-B_pass.rsp> <SHRINCS-L_pass.rsp>
'use strict';
const fs = require('fs'), F = require('./famb.js');
const SL = { digestLen: 32, blkBytes: 4, earlyBreak: true };
let pass = 0, fail = 0;
const ck = (name, ok, extra = '') => { if (ok) pass++; else fail++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${extra ? '  ' + extra : ''}`); };
const parse = (t) => t.split(/\r?\n\s*\r?\n/).filter((b) => /^count\s*=/m.test(b)).map((b) => { const r = {}; for (const line of b.split(/\r?\n/)) { const i = line.indexOf('='); if (i > 0) r[line.slice(0, i).trim()] = line.slice(i + 1).trim(); } return r; });
for (const [name, file] of [['B', process.argv[2]], ['L', process.argv[3]]]) {
  const p = F.PARAMS[name], rec = parse(fs.readFileSync(file, 'utf8')).find((r) => /stateless/.test(r.label));
  const msg = Buffer.from(rec.msg, 'hex'), pk = Buffer.from(rec.pk, 'hex'), sig = Buffer.from(rec.sig, 'hex');
  const v0 = F.verifyStateless(p, msg, sig, pk, SL);
  ck(`${name}: shipped stateless signature (${sig.length} B, count ${rec.count}) verifies`, v0.ok);
  for (const [what, pos] of [['PK.sf byte 0', 0], [`top-layer authentication path, byte ${sig.length - 1}`, sig.length - 1]]) {
    const bad = Buffer.from(sig); bad[pos] ^= 0x01;
    const v = F.verifyStateless(p, msg, bad, pk, SL);
    ck(`${name}: ${what} xor 0x01 is refused, and only at the final PK.root comparison`, !v.ok && v.why === 'final PK.root comparison', v.why);
    const m = F.verifyStateless(p, msg, bad, pk, { ...SL, skipFinalRoot: true });
    ck(`${name}: without the final comparison the changed signature verifies`, m.ok);
  }
}
console.log(`PK.sf flip check: ${pass} passed, ${fail} failed`);
process.exitCode = fail ? 1 : 0;
