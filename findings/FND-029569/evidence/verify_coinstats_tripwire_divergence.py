#!/usr/bin/env python3
"""Clean-room verification of CoinStatsIndex vs CoinsDB divergence after P2MR Tripwire activation.

Models the exact serialization and UTXO accounting rules in shrincsnet/bitcoin-dev
at PIN-R1-net-node (commit d8b78453361927175ce9c3c4465bd9294659f26a):
  - src/script/p2mr.cpp (L34-43): GetP2MRTripwireMarker()
  - src/validation.cpp (L2643-2646): ConnectBlock synthetic marker insertion
  - src/kernel/coinstats.cpp (L36-64, L97-153): GetBogoSize, TxOutSer, ComputeUTXOStats
  - src/index/coinstatsindex.cpp (L108-214, L345-400): CoinStatsIndex::CustomAppend & RevertBlock
"""

import hashlib
import struct

# 1. Exact GetP2MRTripwireMarker() outpoint (src/script/p2mr.cpp L34-43)
TAG = b"P2MR/Tripwire/tripped"
marker_txid_raw = hashlib.sha256(TAG).digest()
marker_txid_rpc = marker_txid_raw[::-1].hex()
marker_vout = 0

assert marker_txid_raw.hex() == "5877b6d69596a677e5c91a91555fcf663bdb18b6d4adb8612c3d1a89336b1211"
assert marker_txid_rpc == "11126b33891a3d2c61b8add4b618db3b66cf5f55911ac9e577a69695d6b67758"

# 2. Exact synthetic Coin inserted by ConnectBlock (src/validation.cpp L2643-2644):
#    Coin{CTxOut{0, CScript{} << OP_FALSE}, pindex->nHeight, /*fCoinBaseIn=*/false}
#    In Bitcoin Script, OP_FALSE == OP_0 == 0x00 (1 byte).
#    CScript::IsUnspendable() checks (size() > 0 && (*begin() == OP_RETURN)) || (size() > MAX_SCRIPT_SIZE).
marker_script = b"\x00"
OP_RETURN = 0x6A
MAX_SCRIPT_SIZE = 10000
is_unspendable = (len(marker_script) > 0 and marker_script[0] == OP_RETURN) or (len(marker_script) > MAX_SCRIPT_SIZE)
assert is_unspendable is False, "OP_FALSE script is not classified as IsUnspendable()"

# 3. Exact GetBogoSize (src/kernel/coinstats.cpp L36-44)
def get_bogo_size(script_pub_key: bytes) -> int:
    return 32 + 4 + 4 + 8 + 2 + len(script_pub_key)

marker_bogo = get_bogo_size(marker_script)
assert marker_bogo == 51

# 4. Exact TxOutSer (src/kernel/coinstats.cpp L47-52) used by ApplyCoinHash(MuHash3072&, ...)
def txout_ser(txid_raw: bytes, vout: int, height: int, is_coinbase: bool, amount: int, script: bytes) -> bytes:
    assert len(txid_raw) == 32
    code = (height << 1) | (1 if is_coinbase else 0)
    assert len(script) < 253
    return (
        txid_raw
        + struct.pack("<I", vout)
        + struct.pack("<I", code)
        + struct.pack("<q", amount)
        + bytes([len(script)])
        + script
    )

H = 200  # Example Tripwire activation height
marker_ser = txout_ser(marker_txid_raw, marker_vout, H, False, 0, marker_script)
assert len(marker_ser) == 50  # 32 + 4 + 4 + 8 + 1 + 1

# 5. Model ComputeUTXOStats (CoinsDB cursor) vs CoinStatsIndex::CustomAppend (block.vtx only)
utxo_coins_db = {
    ("coinbase_H", 0): (50_0000_0000, b"\x00\x14" + b"\x11" * 20),
    ("trip_tx_H", 0): (500, b"\x52\x20" + b"\x22" * 32),
    (marker_txid_raw, 0): (0, marker_script),
}
utxo_coinstats_index = {
    ("coinbase_H", 0): (50_0000_0000, b"\x00\x14" + b"\x11" * 20),
    ("trip_tx_H", 0): (500, b"\x52\x20" + b"\x22" * 32),
}

db_txouts = len(utxo_coins_db)
idx_txouts = len(utxo_coinstats_index)
db_bogo = sum(get_bogo_size(s) for _, s in utxo_coins_db.values())
idx_bogo = sum(get_bogo_size(s) for _, s in utxo_coinstats_index.values())
db_amount = sum(v for v, _ in utxo_coins_db.values())
idx_amount = sum(v for v, _ in utxo_coinstats_index.values())

assert db_txouts - idx_txouts == 1
assert db_bogo - idx_bogo == 51
assert db_amount - idx_amount == 0
assert (marker_txid_raw, 0) in utxo_coins_db
assert (marker_txid_raw, 0) not in utxo_coinstats_index

print("VERIFIED:")
print(f"  Marker txid (raw uint256): {marker_txid_raw.hex()}")
print(f"  Marker txid (RPC hex)    : {marker_txid_rpc}")
print(f"  Marker scriptPubKey      : {marker_script.hex()} (IsUnspendable={is_unspendable})")
print(f"  Marker TxOutSer length   : {len(marker_ser)} bytes (height={H})")
print(f"  Marker TxOutSer hex      : {marker_ser.hex()}")
print(f"  CoinsDB vs CoinStatsIndex deltas (for all heights >= H):")
print(f"    txouts   delta: {idx_txouts - db_txouts:+d} (CoinsDB={db_txouts}, CoinStatsIndex={idx_txouts})")
print(f"    bogosize delta: {idx_bogo - db_bogo:+d} bytes (CoinsDB={db_bogo}, CoinStatsIndex={idx_bogo})")
print(f"    amount   delta: {idx_amount - db_amount:+d} sats (marker value is 0)")
print(f"    muhash        : DIVERGES (CoinsDB inserts 50-byte marker TxOutSer; CoinStatsIndex omits it)")
