// Independent decoder for the synthetic 27-level conformance fixtures.
// No packages, key handling, persistence, or signing.
import { readFileSync } from "node:fs"
import { createHash } from "node:crypto"
import assert from "node:assert/strict"

const vectors = JSON.parse(readFileSync(new URL("./vectors.json", import.meta.url), "utf8"))
assert.equal(vectors.format, "old-rank-intent-v1")
assert.equal(vectors.depth, 27)
const domain = Buffer.from("counter-lab/old-rank-intent/32x257/v1\0", "ascii")
const hex = (buf) => buf.toString("hex")
const hash = (type, ...parts) =>
  createHash("sha256").update(Buffer.concat([domain, Buffer.from([27, type]), ...parts])).digest()

function field(value, width) {
  return typeof value === "string" && value.length === width * 2 && /^[0-9a-f]+$/.test(value)
}

// Construct 33 bytes by Horner evaluation, with an optional high digit.
function encode(digits, tag = 0) {
  let n = BigInt(tag)
  for (let i = 31; i >= 0; --i) n = n * 257n + BigInt(digits[i])
  return Buffer.from(n.toString(16).padStart(66, "0"), "hex")
}

function inspect({ word, key, root, path = vectors.path }) {
  const refuse = { expect: "refuse" }
  if (!field(word, 33) || !field(root, 32) ||
      !Number.isInteger(key) || key < 0 || key >= 2 ** 32 ||
      !Array.isArray(path) || path.length !== 27 || !path.every(p => field(p, 32))) {
    return refuse
  }
  const position = Math.floor(key / 32)
  function opening(digits) {
    let node = hash(0, encode(digits))
    for (let level = 0; level < 27; ++level) {
      const sibling = Buffer.from(path[level], "hex")
      node = position & (1 << level) ? hash(1, sibling, node) : hash(1, node, sibling)
    }
    return hex(node)
  }

  let n = BigInt("0x" + word)
  const digits = []
  for (let j = 0; j < 32; ++j) {
    digits.push(Number(n % 257n))
    n /= 257n
  }
  if (n > 32n) return refuse
  const ranks = [digits]
  if (n > 0n) {
    const proposed = digits.slice()
    if (++proposed[Number(n) - 1] > 256) return refuse
    ranks.push(proposed)
  }
  const matches = ranks.filter(d => opening(d) === root)
  if (matches.length !== 1) return refuse
  const current = matches[0]
  const rank = hex(encode(current))
  const i = key % 32
  if (current[i] === 256) return { expect: "exhausted", rank }
  const next = current.slice()
  ++next[i]
  return { expect: "reservable", rank, next_slot: current[i],
           prepared_word: hex(encode(current, i + 1)), proposed_root: opening(next) }
}

assert.equal(vectors.cases.length, 14)
for (const { name, key, word, root, path, ...expected } of vectors.cases) {
  assert.deepEqual(inspect({ key, word, root, path }), expected, name)
}
console.log("Independent decoder matched all " + vectors.cases.length + " vectors")
