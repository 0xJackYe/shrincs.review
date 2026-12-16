// The scope rules for a finding, what the verdict on one has for effect, and how points are split. The first line is the policy.
import * as C from "../../../checker/src/index.ts";
import { checkFindingRecordScope } from "../../../checker/src/finding-scope.ts";
import { CONTENT, COUNT, finish, int, p, pick, rnd, ROOT, write } from "./source.ts";

/* eslint-disable @typescript-eslint/no-explicit-any */
const some = <X,>(a: readonly X[], n: number): X[] => Array.from({ length: Math.floor(rnd() * (n + 1)) }, () => pick(a));
const policy = C.loadPolicy(ROOT) as any;
const PINS = ["PIN-R4-net-node", "PIN-R4-net-node", "PIN-r4-NET-NODE", "PIN-EXT-net-node", "PIN-R4-libshrincs", "PIN-R4-bip", "PIN-R4-net-explorer", "PIN-EXT-impl-Rue", "PIN-R4-rel-golf", "PIN-R4-net-wallet", "PIN-R4-", "PIN-R\u0663-bip", " ", "", "x", "PIN-R4-net-node\n", "PIN-R4-famB-LOCK"];
const PATHS = ["src/crypto/shrincs.cpp", "src/crypto/p21.h", "src/crypto/shrincs/x.cpp", "src/script/p2mr.cpp", "doc/p2mr-pqc.md", "contrib/p2mr/a/b.py", "contrib/p2mr/", "contrib/p2mr/\u2028", "src/test/data/p2mr_x.json", "test/functional/a/b/feature_p2mr.py", "test/functional/feature_\np521.py", "src/script/interpreter.cpp", "SRC/Script/Interpreter.CPP", "./src/validation.h", "/src/validation.cpp", "//src/validation.cpp", "../src/validation.cpp", "src/policy/policy.cpp", "src/rpc/blockchain.cpp", "src/rpc/Mempool.cpp", "src/rpc/rawtransaction.cpp", " src/rpc/rawtransaction.cpp ", "src/rpc/net.cpp", "src/RPC/", "src/qt/a.cpp", "src/gui/x", "forms/a.UI", "a.ui ", "src/wallet/wallet.cpp", "impl/shrincs.py", "", " ", "/", "./", "\ufeffsrc/qt/a", "\u0085src/qt/a", "src/con\u017fensus/params.h"];
const LINES = ["1", "1-2", " 10-20 ", "\u00a07\u00a0", "", "1-", "\u0663", "1\n", 5, null, undefined, undefined];
const WORDS = ["shrincs", "SHRINCS verifier", "shrincsnet", "shrincsnet/bitcoin-dev", "shrincs.review", "\u017fhrincs", "p2mr", "P2MR", "tripwire", "0xc2", "x0xc2", "é0xc4é", "BIP 360", "bip_360", "wots+c", "wots-tw", "wot\u017f", "xmss", "fxmss", "axmss", "SPHINCS+", "witness v2", "pqc", "PQCs", "src/rpc/blockchain.cpp", "(src/rpc/blockchain.cpp).", "`src/rpc/Mempool.cpp:10`", "src/rpc/net.cpp,", "src/rpc/", "asrc/rpc/net.cpp", "src/rpc/rawtransaction.cpp.", "see src/rpc/.", "\ufeffsrc/rpc/net.cpp", "\u0085src/rpc/net.cpp", "src/rpc/é", "bitcoin-qt", "QDialog", "QDialogs", "éQDialog", "QDialogé", "mainwindow.ui", "a.ui.", "a.uix", "x/y.ui)", "WalletModel::x", "walletmodel", "RPCCon\u017fole", "src/qt/", "src/gui/", "\u2028QWidget\u2029", "😀QWidget😀", "CWallet", "\n", "plain text", ""];
const REFS = ["IMP-net-node", "COD-net-node-a", "COD-net-node-", "COD-net-node-\n", "COD-net-node-\u2028", "IMP-net-wallet", "COD-net-wallet-a", "IMP-impl-rue", "IMP-Impl-RUE", "COD-rue", "COD-rue-a", "COD-ruex", "SPC-famb-lock-x", "SPC-Impl-Chialisp-b", "COD-bench", "IMP-net-explorer", "CON-p2mr", "SPC-bip-x", "IMP-bip-impl", "PIN-R4-net-node", "PIN-R4-rel-golf", "COD-İ", "", "IMN-000001", "PRF-a"];
const text = () => some(WORDS, 4).join(pick([" ", " ", "", "\n", ", "]));
const maybe = (o: any, k: string, f: () => unknown, q = .9) => { if (p(q)) o[k] = p(.02) ? pick([null, 5, [], {}, true]) : f(); };
const BRANCHES = [undefined, undefined, "m/some-work", "t/TASK-000001/LSE-000001", "t/unsolicited-finding/1/FND-000001", "t/TASK-000001/1/FND-000001", "a/FND-000001", "r/REV-000001", "p/x", "orchestrator/a/1"];
const SEV = ["informational", "low", "medium", "high", "critical"], VERDICTS = ["valid", "invalid", "duplicate", "needs-info", "out-of-scope", "trivial"];
const REASONS = ["", "fine", "could not verify the vectors", "Unable to run the harness", "cannot verif", "test vectors could not be checked", "without running tests", "çcannot verify"];
const real = C.loadRepo(CONTENT).findings.map((b: any) => b.finding);
write(policy);
for (let i = 0; i < COUNT; i++) {
  const d: any = p(.15) ? structuredClone(pick(real).data) : { id: "FND-900001", type: "finding" };
  if (d.id === "FND-900001" || p(.4)) {
    maybe(d, "targets", () => some(REFS, 3)); maybe(d, "links", () => some(REFS, 2).map((target) => ({ type: pick(["about", "cites", undefined, 3]), target })), .5);
    maybe(d, "pins", () => some(PINS, 3).map((pin) => { const o: any = {}; maybe(o, "pin", () => pin, .95); maybe(o, "path", () => pick(PATHS), .95); maybe(o, "lines", () => pick(LINES), .7); maybe(o, "symbol", text, .3); return o; }));
    maybe(d, "title", text); maybe(d, "summary", text); maybe(d, "claim", text, .7);
    maybe(d, "task", () => pick(["TASK-000001", "unsolicited-finding", "unsolicited-finding", ""]), .8); maybe(d, "claimed_severity", () => pick(["informational", "informational", "low", "high"])); maybe(d, "finding_type", () => pick(["sec", "impl-bug", "ambiguity", ""]));
  }
  const name = pick(BRANCHES), how = pick(["all", "all", "none", "noStrata", "noDispatch", "emptyStrata"]), amendment = p(.25), data = JSON.parse(JSON.stringify(d));
  const pol = how === "none" ? undefined : structuredClone(policy);
  if (how === "noStrata" || how === "none") delete pol?.strata.inventory_only_pin_keys;
  if (how === "noDispatch") delete pol.dispatch.replenish;
  if (how === "emptyStrata") { pol.strata.inventory_only_pin_keys = ["Rue-x", "impl-", "İ"]; pol.dispatch.replenish.excluded_pin_keys = ["", "impl-rue", 4, "net-node"]; }
  const branch = name === undefined ? undefined : C.parseBranch(name)!;
  let issues: unknown; try { issues = checkFindingRecordScope("findings/FND-900001/finding.md", data, { ...(branch ? { branch } : {}), body: "b", ...(pol ? { policy: pol } : {}), amendment }); } catch { issues = "throws"; }
  const des: any = { object: pick(["FND-000001", "TVS-000001", "ADP-1", "xTVS-1", "CON-a"]), verdict: pick(VERDICTS), severity: p(.6) ? pick(SEV) : null, duplicate_of: p(.5) ? "FND-000002" : null, effect: pick(["decides", "decides", "provisional"]), confirmed: p(.4), at: "", proof_related: p(.2), prover_verified: p(.5) };
  if (p(.7)) des.confidence = pick([.5, .74, .75, 1]); if (p(.5)) des.unverified_execution = p(.6); if (p(.5)) des.execution_verified = p(.6);
  const kind = pick(["finding", "object"]), claimed: any = p(.6) ? pick(SEV) : null, reasoning = pick(REASONS), verified = p(.5);
  const effect = [C.designationEffect(kind as any, des.severity, des.verdict, { object: des.object, claimedSeverity: claimed, ...(des.confidence === undefined ? {} : { confidence: des.confidence }), reasoning, executionVerified: verified }), C.designationRequiresConfirmation(des, claimed), C.designationState(des, claimed)];
  const total = pick([0, 1, 2, 15, 100, 800, 12345, -1, -7, -100]), weights = Array.from({ length: int(7) }, () => pick([0, 0, 1, 1, 1 / 3, 0.5, 7, 6, 4, 0.1, -1]));
  const split = C.splitHalfEven(total, weights);
  write({ total, weights, split, data, branch: name ?? null, how, amendment, issues, des, kind, claimed, reasoning, verified, effect });
}
await finish();
