# Local, offline reproduction

Base: `pGerhart/SHRINCS-MPC` commit `431a01456b2376fb9bb0082ba7da2b19af1822e0` (the R1 MPC pin). The patch adds test-only fault injection and a `Node::run` test; it does not change honest-party protocol logic. Apply it to a clean checkout of that commit.

```sh
git apply repro.patch
cargo test --offline --locked -p node --features adversary \
  final_prf_message_can_split_persisted_keygen_outcomes -- --nocapture
```

The captured run used Rust `1.89.0` from `rust:1.89.0-slim` in a non-root container started with `--network none`, `--read-only`, `--cap-drop ALL`, `--security-opt no-new-privileges`, no secrets, and a vendored set of the exact checksum-verified `Cargo.lock` dependencies. Dependency downloads happened before the offline run. The test uses in-process channels and a test-only seed; it does not access Bitcoin, regtest, SHRINCSNET, or an HTTP/TCP node.

The fourth party's only deviation is to shorten its single sender message to P2 at the last AND depth of the post-DKG `prf_keys` compression. The test asserts P0 and P1 report `ok:true` with an in-memory key, while P2 reports `ok:false` and has no key. The full captured output is in `repro.log`. Runtime statistics vary by host; the result fields and identical public key are the evidence.
