'use strict';
// Family-B verification primitives, own code derived only from the Family-B LaTeX specification text
// (BlockstreamResearch/shrincs-specification @85e77944, content/5-*.tex .. 10-*.tex). Verification only.
// Spec-text ambiguities are exposed as options (see verifyStateless):
//   digestLen   16 (H_msg_pors "[0:n]") or 32 (pors_digest_to_indices "digest: 32-byte value"; FND-001676)
//   blkBytes    byte width of blk in H_xof_pors (the text gives no encoding); blkLE little-endian instead of big-endian
//   earlyBreak  pors_octopus step 7f "if |I| == 1 and I[0][1] == 0: break" taken literally (FND-003661)
//   strictBlk   pors_digest_to_indices returns only at blk == min_blk - 1 (literal text; FND-003222/FND-005912)
const crypto = require('crypto');
const n = 16;
let calls = 0;
const sha = (...parts) => { calls++; const h = crypto.createHash('sha256'); for (const p of parts) h.update(p); return h.digest(); };
const Z48 = Buffer.alloc(48);
const Tw = (pkSeed, adrs, m) => sha(pkSeed, Z48, adrs, m).subarray(0, n);
const be4 = (x) => { const b = Buffer.alloc(4); b.writeUInt32BE(x >>> 0); return b; };
const T = { SF_WOTS_HASH: 0, SF_WOTS_PK: 1, SF_TREE: 2, SF_WOTS_GRIND: 3, SF_H_MSG: 4, SF_WOTS_PRF: 5,
  PORS_HASH: 6, PORS_TREE: 7, PORS_PK: 8, PORS_PRF: 9, PORS_XOF: 0x0a,
  SL_WOTS_HASH: 0x0b, SL_WOTS_PK: 0x0c, SL_TREE: 0x0d, SL_WOTS_GRIND: 0x0e, SL_H_MSG: 0x0f, SL_WOTS_PRF: 0x10, ROOT: 0x11 };
// 4-params.tex (margin/offset from 9-pors.tex, section "Digest to Indices")
const PARAMS = {
  B: { w: 256, l: 16, S: 2040, hsf: 141, hsl: 24, d: 2, hp: 12, t: 9245141, b: 24, k: 6, mmax: 91, c: 4, R: 32, margin: 7, offset: 16 },
  L: { w: 4, l: 64, S: 140, hsf: 189, hsl: 24, d: 2, hp: 12, t: 9245141, b: 24, k: 6, mmax: 91, c: 4, R: 32, margin: 7, offset: 16 },
  B32: { w: 256, l: 16, S: 2040, hsf: 210, hsl: 32, d: 4, hp: 8, t: 109571, b: 17, k: 11, mmax: 111, c: 4, R: 32, margin: 10, offset: 16 },
};
// ADRS = layer(4) || tree(12) || type(4) || words(12)
const A = {
  new: () => Buffer.alloc(32),
  layer: (a, v) => be4(v).copy(a, 0),
  tree: (a, v) => { const b = Buffer.alloc(12); let x = BigInt(v); for (let i = 11; i >= 0; i--) { b[i] = Number(x & 0xffn); x >>= 8n; } b.copy(a, 4); },
  typeClear: (a, t) => { be4(t).copy(a, 16); a.fill(0, 20, 32); },
  keypair: (a, v) => be4(v).copy(a, 20), chain: (a, v) => be4(v).copy(a, 24), hash: (a, v) => be4(v).copy(a, 28),
  treeHeight: (a, v) => be4(v).copy(a, 24), treeIndex: (a, v) => be4(v).copy(a, 28),
};
function baseW(m, w, outLen) {
  const lw = Math.log2(w), out = []; let inIdx = 0, bits = 0, total = 0;
  for (let i = 0; i < outLen; i++) { if (bits === 0) { total = m[inIdx++]; bits = 8; } bits -= lw; out.push((total >> bits) & (w - 1)); }
  return out;
}
function chain(x, start, steps, pkSeed, adrs) { let t = x; for (let i = start; i < start + steps; i++) { A.hash(adrs, i); t = Tw(pkSeed, adrs, t); } return t; }
const types = (mode) => mode === 'SF' ? { HASH: T.SF_WOTS_HASH, PK: T.SF_WOTS_PK, PRF: T.SF_WOTS_PRF, GRIND: T.SF_WOTS_GRIND, HMSG: T.SF_H_MSG }
  : { HASH: T.SL_WOTS_HASH, PK: T.SL_WOTS_PK, PRF: T.SL_WOTS_PRF, GRIND: T.SL_WOTS_GRIND, HMSG: T.SL_H_MSG };
// 6-wots+c.tex wots_pkFromSig; sig = R(R_SIZE) || ctr(c) || l chains
function wotsPkFromSig(p, sig, m, pkSeed, pkRoot, adrs, keypair, mode, isInternal) {
  const ty = types(mode);
  const R = sig.subarray(0, p.R), ctr = sig.subarray(p.R, p.R + p.c), cs = p.R + p.c;
  let digest = m;
  if (!isInternal) { A.typeClear(adrs, ty.HMSG); digest = sha(pkSeed, Z48, adrs, R, pkRoot, m).subarray(0, n); }
  A.typeClear(adrs, ty.GRIND); A.keypair(adrs, keypair);
  const msg = baseW(sha(pkSeed, Z48, adrs, digest, ctr).subarray(0, n), p.w, p.l);
  const sum = msg.reduce((s, x) => s + x, 0);
  if (sum !== p.S) return { err: 'sum', sum };
  const tmp = [];
  for (let i = 0; i < p.l; i++) {
    A.typeClear(adrs, ty.HASH); A.keypair(adrs, keypair); A.chain(adrs, i);
    tmp.push(chain(sig.subarray(cs + i * n, cs + (i + 1) * n), msg[i], p.w - 1 - msg[i], pkSeed, adrs));
  }
  A.typeClear(adrs, ty.PK); A.keypair(adrs, keypair);
  return { pk: Tw(pkSeed, adrs, Buffer.concat(tmp)), ctr: ctr.readUInt32BE(0) };
}
// 7-xmss.tex xmss_pkFromSig (stateless layer)
function xmssPkFromSig(p, wotsSig, auth, m, pkSeed, pkRoot, adrs, idx) {
  const r = wotsPkFromSig(p, wotsSig, m, pkSeed, pkRoot, adrs, idx, 'SL', true);
  if (!r.pk) return r;
  let node = r.pk;
  for (let h = 0; h < p.hp; h++) {
    A.typeClear(adrs, T.SL_TREE); A.treeHeight(adrs, h + 1); A.treeIndex(adrs, idx >>> 1);
    const an = auth.subarray(h * n, (h + 1) * n);
    node = (idx & 1) === 0 ? Tw(pkSeed, adrs, Buffer.concat([node, an])) : Tw(pkSeed, adrs, Buffer.concat([an, node]));
    idx >>>= 1;
  }
  return { pk: node, ctr: r.ctr };
}
// big-endian bit extraction (9-pors.tex note on extract_bits)
function extractBits(buf, off, len) { let v = 0n; for (let i = 0; i < len; i++) { const bit = off + i; v = (v << 1n) | BigInt((buf[bit >> 3] >> (7 - (bit & 7))) & 1); } return v; }
const ceilDiv = (a, b) => (a + b - 1n) / b;
function porsConsts(p) {
  const t = BigInt(p.t), b = BigInt(p.b), k = BigInt(p.k);
  const cPer = 256n / b, ck = ceilDiv((1n << b) * k, t);       // roundup(2^b * k / t)
  const minBlk = ceilDiv(ck, cPer);
  const totalBits = (ck + BigInt(p.margin)) * b + BigInt(p.offset) + BigInt(p.hsl);
  const htOffset = (ck + BigInt(p.margin)) * b + BigInt(p.offset);
  return { cPer: Number(cPer), minBlk: Number(minBlk), totalBits: Number(totalBits), htOffset: Number(htOffset), ck: Number(ck) };
}
// 9-pors.tex pors_digest_to_indices; returns indices in found order plus the slot positions used
function digestToIndices(p, pkSeed, digest, o = {}) {
  const K = porsConsts(p), adrs = A.new(); A.typeClear(adrs, T.PORS_XOF);
  const indices = [], slots = [], blocks = [];
  for (let blk = 0; blk < 64; blk++) {
    let blkEnc = Buffer.alloc(o.blkBytes || 4);
    if (blkEnc.length === 8) { if (o.blkLE) blkEnc.writeBigUInt64LE(BigInt(blk)); else blkEnc.writeBigUInt64BE(BigInt(blk)); }
    else if (o.blkLE) blkEnc.writeUIntLE(blk, 0, blkEnc.length); else blkEnc.writeUIntBE(blk, 0, blkEnc.length);
    const block = sha(pkSeed, Z48, adrs, digest, blkEnc); blocks.push(block);
    for (let i = 0; i < K.cPer; i++) {
      if (indices.length === p.k) break;
      const cand = Number(extractBits(block, i * p.b, p.b));
      if (cand < p.t && !indices.includes(cand)) { indices.push(cand); slots.push(blk * 256 + i * p.b); }
    }
    if (indices.length === p.k && (o.strictBlk ? blk === K.minBlk - 1 : blk >= K.minBlk - 1)) {
      const xof = Buffer.concat(blocks);
      return { indices, slots, xof, blocksUsed: blk + 1 };
    }
    if (o.strictBlk && blk >= K.minBlk - 1) return { err: 'no-return-at-min_blk' };
  }
  return { err: 'abort' };
}
// 10-shrincs.tex parse_idx
function parseIdx(p, xof) {
  const K = porsConsts(p); let idx = extractBits(xof, K.htOffset, p.hsl);
  const tree = [], leaf = [];
  for (let layer = 0; layer < p.d; layer++) { leaf.push(Number(idx & ((1n << BigInt(p.hp)) - 1n))); idx >>= BigInt(p.hp); tree.push(idx); }
  return { tree, leaf, ht: extractBits(xof, K.htOffset, p.hsl) };
}
// 9-pors.tex pors_octopus (indices sorted ascending)
function porsOctopus(p, indices, o = {}) {
  const h = Math.ceil(Math.log2(p.t)), s = p.t - 2 ** (h - 1);
  let I = [], P = []; const Aset = [];
  for (const i of indices) { if (i < 2 * s) I.push([0, i]); else P.push([1, i - s]); }
  for (let lvl = 0; lvl < h; lvl++) {
    const next = []; let i = 0;
    while (i < I.length) {
      const [, idx] = I[i], sib = idx ^ 1;
      if (i + 1 < I.length && I[i + 1][1] === sib) i += 2; else { Aset.push([lvl, sib]); i += 1; }
      next.push([lvl + 1, idx >>> 1]);
    }
    I = next.concat(P); P = [];
    if (o.earlyBreak && I.length === 1 && I[0][1] === 0) break;
  }
  return Aset;
}
// 9-pors.tex pors_pkFromSig; adrs carries layer and tree address set by the caller
function porsPkFromSig(p, porsSig, indices, pkSeed, adrs, o = {}) {
  const h = Math.ceil(Math.log2(p.t)), s = p.t - 2 ** (h - 1);
  let off = p.R, I = [], P = [], authUsed = 0;
  for (let i = 0; i < p.k; i++) {
    const sk = porsSig.subarray(off, off + n); off += n;
    A.typeClear(adrs, T.PORS_HASH); A.keypair(adrs, 0); A.treeHeight(adrs, 0); A.treeIndex(adrs, indices[i]);
    const val = Tw(pkSeed, adrs, sk);
    if (indices[i] < 2 * s) I.push([0, indices[i], val]); else P.push([1, indices[i] - s, val]);
  }
  for (let lvl = 0; lvl < h; lvl++) {
    const paired = I.map(() => false);
    for (let i = 0; i < I.length; i++) if (i + 1 < I.length && I[i + 1][1] === (I[i][1] ^ 1)) { paired[i] = true; paired[i + 1] = true; }
    const next = [];
    for (let i = 0; i < I.length; i++) {
      const [, idx, val] = I[i];
      if (paired[i] && (idx & 1) === 0) continue;
      A.typeClear(adrs, T.PORS_TREE); A.keypair(adrs, 0); A.treeHeight(adrs, lvl + 1); A.treeIndex(adrs, idx >>> 1);
      let parent;
      if (paired[i]) parent = Tw(pkSeed, adrs, Buffer.concat([I[i - 1][2], val]));
      else {
        const av = porsSig.subarray(off, off + n); off += n; authUsed++;
        parent = (idx & 1) === 0 ? Tw(pkSeed, adrs, Buffer.concat([val, av])) : Tw(pkSeed, adrs, Buffer.concat([av, val]));
      }
      next.push([lvl + 1, idx >>> 1, parent]);
    }
    I = next.concat(P); P = [];
    if (o.earlyBreak && I.length === 1 && I[0][1] === 0) break;   // same stop rule as pors_octopus step 7f (not in the text of pors_pkFromSig)
  }
  A.typeClear(adrs, T.PORS_PK);
  return { pk: Tw(pkSeed, adrs, I[0][2]), authUsed };
}
// 10-shrincs.tex SHRINCS.VerifyStateless
function verifyStateless(p, m, sig, pk, o = {}) {
  const pkSeed = pk.subarray(0, n), pkRoot = pk.subarray(n, 2 * n), info = {};
  const pkSf = sig.subarray(0, n); let off = n;
  const porsSize = p.R + (p.k + p.mmax) * n, porsSig = sig.subarray(off, off + porsSize); off += porsSize;
  const xmssSize = p.R + p.c + p.l * n + p.hp * n;
  if (sig.length !== n + porsSize + p.d * xmssSize) return { ok: false, why: 'length' };
  const R = porsSig.subarray(0, p.R);
  const adrs = A.new(); A.typeClear(adrs, T.SL_H_MSG);
  const digest = sha(pkSeed, Z48, adrs, R, pkRoot, m).subarray(0, o.digestLen || n);
  const di = digestToIndices(p, pkSeed, digest, o);
  if (di.err) return { ok: false, why: di.err };
  const sorted = [...di.indices].sort((a, b) => a - b);
  const Aset = porsOctopus(p, sorted, o);
  info.indices = sorted; info.slots = di.slots; info.blocksUsed = di.blocksUsed; info.auth = Aset.length;
  if (Aset.length > p.mmax) return { ok: false, why: '|A| > m_max', info };
  for (let i = p.R + p.k * n + Aset.length * n; i < porsSize; i += n) if (!porsSig.subarray(i, i + n).equals(Buffer.alloc(n))) return { ok: false, why: 'padding', info };
  const { tree, leaf, ht } = parseIdx(p, di.xof); info.ht = ht; info.tree = tree; info.leaf = leaf;
  const a2 = A.new(); A.layer(a2, 0); A.tree(a2, tree[0] * (1n << BigInt(p.hp)) + BigInt(leaf[0]));
  const pr = porsPkFromSig(p, porsSig, sorted, pkSeed, a2, o); info.authUsed = pr.authUsed;
  let msg = pr.pk; info.ctrs = []; info.wotsR = [];
  for (let layer = 0; layer < p.d; layer++) {
    const xs = sig.subarray(off, off + xmssSize); off += xmssSize;
    const ws = xs.subarray(0, p.R + p.c + p.l * n), auth = xs.subarray(p.R + p.c + p.l * n);
    info.wotsR.push(ws.subarray(0, p.R).toString('hex'));
    const a3 = A.new(); A.layer(a3, layer); A.tree(a3, tree[layer]);
    const r = xmssPkFromSig(p, ws, auth, msg, pkSeed, pkRoot, a3, leaf[layer]);
    if (!r.pk) return { ok: false, why: `layer ${layer}: WOTS+C ${r.err} ${r.sum}`, info };
    info.ctrs.push(r.ctr); msg = r.pk;
  }
  const a4 = A.new(); A.typeClear(a4, T.ROOT);
  info.pkSl = msg.toString('hex');
  if (o.skipFinalRoot) return { ok: true, why: 'final PK.root comparison skipped (mutant)', info };
  return { ok: Tw(pkSeed, a4, Buffer.concat([pkSf, msg])).equals(pkRoot), why: 'final PK.root comparison', info };
}

// 6-uxmss.tex / 10-shrincs.tex stateful verification (moved here from scripts/famb-stateful-check.js, same code)
function uxmssPkFromSig(p, wotsSig, auth, m, pkSeed, pkRoot, adrs, q) {
  A.layer(adrs, 0); A.tree(adrs, 0);
  const r = wotsPkFromSig(p, wotsSig, m, pkSeed, pkRoot, adrs, q, 'SF', false);
  if (!r.pk) return r;
  let node = r.pk;
  A.typeClear(adrs, T.SF_TREE);
  if (q <= p.hsf) {
    A.treeHeight(adrs, p.hsf - (q - 1)); A.treeIndex(adrs, 0); node = Tw(pkSeed, adrs, Buffer.concat([node, auth.subarray(0, n)]));
    for (let i = 1; i <= q - 1; i++) { A.treeHeight(adrs, p.hsf - (q - 1 - i)); A.treeIndex(adrs, 0); node = Tw(pkSeed, adrs, Buffer.concat([auth.subarray(i * n, (i + 1) * n), node])); }
  } else {
    for (let i = 0; i < p.hsf; i++) { A.treeHeight(adrs, i + 1); A.treeIndex(adrs, 0); node = Tw(pkSeed, adrs, Buffer.concat([auth.subarray(i * n, (i + 1) * n), node])); }
  }
  return { pk: node, ctr: r.ctr };
}
function verifyStateful(p, m, sig, pk) {
  const pkSeed = pk.subarray(0, n), pkRoot = pk.subarray(n, 2 * n);
  const pkSl = sig.subarray(0, n), ux = sig.subarray(n), wsz = p.R + p.c + p.l * n, authLen = ux.length - wsz;
  if (authLen < 0 || authLen % n) return { ok: false, why: 'length' };
  const qRaw = authLen / n;
  if (qRaw < 1 || qRaw > p.hsf) return { ok: false, why: 'q range' };
  const cands = qRaw < p.hsf ? [qRaw] : [p.hsf, p.hsf + 1], whys = [];
  for (const q of cands) {
    const adrs = A.new();
    const r = uxmssPkFromSig(p, ux.subarray(0, wsz), ux.subarray(wsz), m, pkSeed, pkRoot, adrs, q);
    if (!r.pk) { whys.push(`q ${q}: WOTS+C sum ${r.sum}`); continue; }
    A.layer(adrs, 0); A.tree(adrs, 0); A.typeClear(adrs, T.ROOT);
    if (Tw(pkSeed, adrs, Buffer.concat([r.pk, pkSl])).equals(pkRoot)) return { ok: true, q, ctr: r.ctr };
    whys.push(`q ${q}: final PK.root comparison`);
  }
  return { ok: false, why: whys.join('; ') };
}
module.exports = { uxmssPkFromSig, verifyStateful,  n, T, PARAMS, A, Tw, sha, baseW, chain, wotsPkFromSig, xmssPkFromSig, extractBits, porsConsts, digestToIndices, parseIdx,
  porsOctopus, porsPkFromSig, verifyStateless, calls: () => calls, resetCalls: () => { calls = 0; } };
