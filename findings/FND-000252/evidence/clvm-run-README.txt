Execution of chialisp-shrincs verify.clsp (285fd6f3, blob 64b6a522) on 37 cases, 2026-12-12.

Environment: Docker Desktop 29.10.1 container, --network none, --read-only root, --tmpfs /tmp,
--user 65534:65534, --cap-drop ALL, --security-opt no-new-privileges; only an input folder mounted
read-only (the two .clsp files, the cases and clvm_runner.py). No secrets mounted. Image: python:3.12-slim
plus chialisp 0.7.0 from PyPI (the Chia-Network compiler, formerly clvm_tools_rs; 0.4.0 under the old name
cannot compile standard-cl-26). The package's console scripts are not installed, so clvm_runner.py calls
its run and brun tools through chialisp.launch_tool (brun at stage 0).

Programs:
- verify:       the pinned verify.clsp, unmodified.
- verify_pad8:  a local copy that differs in exactly one token: the 4-byte zero atom before the counter in
                the H_grind input (verify.clsp L68) widened to 8 zero bytes, as in R1 SHRINCS.md L1012.
                Used only for this test; not distributed.

Cases (arguments as CLVM text atoms: public key, 32-byte message, signature):
- own-*:  all 18 vectors in the port's own vectors.json (generated from the a5891ec5 reference): 15 stateful,
          3 stateless.
- node-*: every valid row of the SHRINCSNET node's src/test/data/shrincs_vectors.json (d8b78453, blob
          29175c1f) with a 32-byte message and empty context: 16 stateful, 3 stateless.

Result (clvm-run-output.txt):
- own stateful 15:   verify ACCEPT 15/15, verify_pad8 REJECT 15/15
- node stateful 16:  verify REJECT 16/16 (clvm raise), verify_pad8 ACCEPT 16/16
- stateless 6:       ACCEPT under both programs, identical cost
