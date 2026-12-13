// Independent reader for endpoints.jsonl. Only built-in Node.js modules.
const assert = require('node:assert/strict')
const { createHash } = require('node:crypto')
const { readFileSync } = require('node:fs')
const { join } = require('node:path')

const records = readFileSync(join(__dirname, 'endpoints.jsonl'), 'utf8')
  .trim().split(/\r?\n/).map(JSON.parse)
const rows = records.slice(0, 8)
const checks = records.slice(8)
const seed = Buffer.from('000102030405060708090a0b0c0d0e0f', 'hex')

// Height 254, leaf 1. The two numeric tags are WotsCHash and WotsCPk.
function hash(tag, i, step, ...nodes) {
  const address = Buffer.alloc(22)
  address[0] = 254
  address.writeBigUInt64BE(1n, 1)
  address[9] = tag
  address.writeUInt32BE(i, 14)
  address.writeUInt32BE(step, 18)
  const h = createHash('sha256').update(seed).update(Buffer.alloc(48)).update(address)
  for (const node of nodes) h.update(node)
  return h.digest().subarray(0, 16)
}

function complete(i, start, node) {
  for (let step = start; step < 15; step++) node = hash(16, i, step, node)
  return node
}

const controls = new Set(), singles = new Set(), pairs = new Set(), results = new Set()
for (const [k, row] of rows.entries()) {
  assert.equal(row.row, k)
  assert.match(row.packed, /^[0f]{32}$/)
  assert.equal(row.packed.split('f').length, 17)
  assert.match(row.nodes, /^[0-9a-f]{1024}$/)
  for (let i = 0; i < 32; i++) {
    const start = Buffer.alloc(16)
    start[15] = i
    const original = row.packed[i] === '0' ? start : complete(i, 0, start)
    assert.equal(original.toString('hex'), row.nodes.slice(32*i, 32*i+32))
  }
}

for (const {row, flip, expected} of checks) {
  const packed = Buffer.from(rows[row].packed, 'hex')
  const data = Buffer.from(rows[row].nodes, 'hex')
  const digit = i => i % 2 ? packed[i >> 1] & 15 : packed[i >> 1] >> 4
  for (const i of flip) {
    assert.ok(Number.isInteger(i) && i >= 0 && i < 32)
    data[16*i] ^= 1
  }
  if (flip.length === 2) {
    assert.deepEqual(flip.map(digit), [15, 0])
    pairs.add(flip.join(','))
  } else if (flip.length === 1) {
    singles.add([flip[0], digit(flip[0])].join(','))
  } else {
    assert.equal(flip.length, 0)
    controls.add(row)
  }

  const tips = []
  for (let i = 0; i < 32; i++) {
    tips.push(complete(i, digit(i), data.subarray(16*i, 16*i+16)))
  }
  const value = hash(17, 0, 0, ...tips).toString('hex')
  assert.equal(value, expected)
  assert.equal(value === 'c70aecc7781aa6db04e943040cfddac2', flip.length === 0)
  results.add(value)
}
assert.deepEqual([checks.length, controls.size, singles.size, pairs.size, results.size],
                 [1064, 8, 64, 992, 1057])
console.log('Matched 8 controls, 64 single changes and 992 ordered pairs.')
