// B78 evidence: a Family-B stateless signature built from public data only (PK.seed, PK.root, message) that passes
// every check of VerifyStateless except the final PK.root comparison. The own spec-text verifier (lib/famb.js) rejects
// it only at that last step; with that step removed (the mutant "root == pk.root" -> true) it accepts the forgery.
// Keys: the public keys of the shrincs-rs answer files (tests/SHRINCS-{B,L}_fail.rsp, count = 0), read as data.
// Usage: node famb-stateless-forgery.js <SHRINCS-B_fail.rsp> <SHRINCS-L_fail.rsp>
'use strict';
const fs = require('fs'), crypto = require('crypto');
const F = require('./famb.js');
const { n, T, A, PARAMS } = F, SL = { digestLen: 32, blkBytes: 4, earlyBreak: true }, Z48 = Buffer.alloc(48);
let pass = 0, fail = 0;
const ck = (name, ok, extra = '') => { if (ok) pass++; else fail++; console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${extra ? '  ' + extra : ''}`); };
const firstPk = (file) => { const m = fs.readFileSync(file, 'utf8').match(/^pk\s*=\s*([0-9a-f]{64})/m); return Buffer.from(m[1], 'hex'); };
function forge(p, pk, msg) {
  const pkSeed = pk.subarray(0, n), pkRoot = pk.subarray(n, 2 * n), t0 = Date.now();
  // 1. grind the PORS randomizer R until the digest yields k indices whose Octopus set fits into m_max slots
  let R, di, sorted, Aset, tries = 0;
  for (;;) {
    R = crypto.createHash('sha256').update('public-data-only R ' + tries++).digest();
    const adrs = A.new(); A.typeClear(adrs, T.SL_H_MSG);
    const digest = F.sha(pkSeed, Z48, adrs, R, pkRoot, msg).subarray(0, SL.digestLen);
    di = F.digestToIndices(p, pkSeed, digest, SL); if (di.err) continue;
    sorted = [...di.indices].sort((a, b) => a - b); Aset = F.porsOctopus(p, sorted, SL);
    if (Aset.length <= p.mmax) break;
  }
  // 2. PORS part: R, then all-zero leaf secrets and authentication nodes (zero padding is what the verifier wants)
  const porsSig = Buffer.concat([R, Buffer.alloc((p.k + p.mmax) * n)]);
  const { tree, leaf } = F.parseIdx(p, di.xof);
  const a2 = A.new(); A.layer(a2, 0); A.tree(a2, tree[0] * (1n << BigInt(p.hp)) + BigInt(leaf[0]));
  let node = F.porsPkFromSig(p, porsSig, sorted, pkSeed, a2, SL).pk;
  // 3. hypertree: per layer grind only the public WOTS+C counter until the digits sum to S; chains and path are zero
  const layers = [], ctrs = [];
  for (let layer = 0; layer < p.d; layer++) {
    let r = null, ctr = 0, ws;
    for (; ; ctr++) {
      ws = Buffer.concat([Buffer.alloc(p.R), Buffer.from([ctr >>> 24, (ctr >>> 16) & 255, (ctr >>> 8) & 255, ctr & 255]), Buffer.alloc(p.l * n)]);
      const a3 = A.new(); A.layer(a3, layer); A.tree(a3, tree[layer]);
      r = F.xmssPkFromSig(p, ws, Buffer.alloc(p.hp * n), node, pkSeed, pkRoot, a3, leaf[layer]);
      if (r.pk) break;
    }
    ctrs.push(ctr); layers.push(Buffer.concat([ws, Buffer.alloc(p.hp * n)])); node = r.pk;
  }
  const sig = Buffer.concat([Buffer.alloc(n), porsSig, ...layers]); // PK.sf = 0^16
  return { sig, tries, auth: Aset.length, ctrs, ms: Date.now() - t0 };
}
for (const [name, file] of [['B', process.argv[2]], ['L', process.argv[3]]]) {
  const p = PARAMS[name], pk = firstPk(file), msg = Buffer.from(`forged for SHRINCS-${name} from public data only`);
  const f = forge(p, pk, msg);
  console.log(`  ${name}: ${f.sig.length} B, ${f.tries} R tries, |A| = ${f.auth}, WOTS+C counters ${f.ctrs.join(', ')}, ${f.ms} ms`);
  ck(`${name}: forged signature has the stateless length SL_SIZE = ${f.sig.length}`, f.sig.length === { B: 2568, L: 4104 }[name]);
  const v = F.verifyStateless(p, msg, f.sig, pk, SL);
  ck(`${name}: own spec-text verifier rejects it, and only at the last step`, !v.ok && v.why === 'final PK.root comparison', v.why);
  const m = F.verifyStateless(p, msg, f.sig, pk, { ...SL, skipFinalRoot: true });
  ck(`${name}: the same verifier without the final PK.root comparison accepts it`, m.ok);
  try { fs.writeFileSync(`forgery-${name}.hex`, `pk ${pk.toString('hex')}\nmsg ${msg.toString('hex')}\nsig ${f.sig.toString('hex')}\n`); } catch (e) { console.log(`  (could not write forgery-${name}.hex: ${e.code})`); }
}
console.log(`Stateless forgery check: ${pass} passed, ${fail} failed`);
process.exitCode = fail ? 1 : 0;
