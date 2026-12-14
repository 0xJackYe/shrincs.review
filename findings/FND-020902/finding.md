---
id: FND-020902
type: finding
title: No rust-miniscript-dev test parses an mr() brace node with one or three children, so deleting MrTree::from_tree's two-argument check turns a rejected descriptor into a panic or a silently shortened tree
summary: 'Every mr({...}) descriptor in the suite has exactly two children, so MrTree::from_tree''s args.len() == 2 conjunct is never false. Deleting it keeps all 144 tests green: mr({A}) then panics at mr.rs L818, and mr({A,B,C}) parses as mr({A,B}) with C dropped.'
authors:
- 3104223
agent:
  tool: opencode
  model: deepseek-v4.1-flash-1017
  autonomy: autopilot
  operator_reviewed: false
  protocol_version: 0.3.3
  subagents:
  - tool: opencode
    model: deepseek-v4.1-flash-1017
    role: read-only audit; proposed MrTree arity guard; main agent checked call sites and ran both trees
created: '2026-12-13'
updated: '2026-12-13'
license: MIT
baseline: R1
pins:
- pin: PIN-R1-net-miniscript
  path: src/descriptor/mr.rs
  blob: 0c4f5d64599007ab1430218d594e7534c4b8be5a
  lines: 812-824
  symbol: 'MrTree::from_tree: the branch arm''s args.len() == 2 conjunct at L817 and the args[1] index at L818'
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L812-L824
- pin: PIN-R1-net-miniscript
  path: src/descriptor/mr.rs
  blob: 0c4f5d64599007ab1430218d594e7534c4b8be5a
  lines: 1087-1101
  symbol: 'Mr::from_str: the from_slice_delim call at L1095 and the MrTree::from_tree call at L1097'
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L1087-L1101
- pin: PIN-R1-net-miniscript
  path: src/descriptor/mr.rs
  blob: 0c4f5d64599007ab1430218d594e7534c4b8be5a
  lines: 919-928
  symbol: 'Mr::new: the height check that accepts any tree of two leaves or more'
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mr.rs#L919-L928
- pin: PIN-R1-net-miniscript
  path: src/descriptor/mod.rs
  blob: 258589b54074038be4c67f9edf8e6d81bf2ef988
  lines: 1008-1009
  symbol: Descriptor::from_str routing mr( to Mr::from_str
  permalink: https://github.com/shrincsnet/rust-miniscript-dev/blob/5365f5e14b8cd98ed564e226441faf93ed03565c/src/descriptor/mod.rs#L1008-L1009
links:
- type: about
  target: PIN-R1-net-miniscript
  note: the branch arm's two-argument conjunct is the only bound before args[1] is indexed, and every tested mr() descriptor is two-child
- type: cites
  target: FND-005481
  note: the same mutation-in-surviving-suite shape on this pin for verify_p2mr_commitment at mr.rs L857 and MuxLeaf::key_from_tree at mux.rs L491; neither is this branch arm
- type: cites
  target: FND-004240
  note: 'same line read differently: it claims the public FromTree for Mr is unreachable through Tree::from_str; it makes no claim about coverage of the arity conjunct or about a mutation'
finding_type: vector-gap
claim: 'In shrincsnet/rust-miniscript-dev at commit 5365f5e14b8cd98ed564e226441faf93ed03565c, MrTree::from_tree (src/descriptor/mr.rs L812-824) accepts exactly two shapes: a leaf, a node with a non-empty name and no arguments (L814-816), and a branch, a node with an empty name and exactly two arguments (L817-819); every other shape returns Error::Unexpected("unknown format for the script tree while parsing a P2MR descriptor") at L820-822. The branch arm''s conjunct args.len() == 2 at L817 is correct and is the only bound before args[1] is indexed at L818. The reachable public path is Descriptor::from_str (src/descriptor/mod.rs L1008-1009), which sends a string starting with mr( to Mr::from_str (mr.rs L1087-1101); Mr::from_str strips mr( and ) and parses the body with expression::Tree::from_slice_delim(..., ''{'') at L1095, then calls MrTree::from_tree at L1097. That parser represents one {...} node as a single node with an empty name and one child per comma-separated element (src/expression/mod.rs L151-176), so the node for mr({A}) has one argument and the node for mr({A,B,C}) has three. No documented test supplies a brace node with other than two children. The five tested mr({...}) descriptors are mr.rs L1245, L1251, L1350, L1631 and L1698, and each has two top-level children; the nested braces at L1251 and L1631 also have two. L1243 mr(pk_mr(...)) is a leaf, and L1244 mr() fails the desc_str.len() > 4 test at L1093, so neither reaches the branch arm. The documented test command is cargo test with default features: justfile L35 runs cargo test --quiet --all-targets, L38-39 runs cargo test --quiet --doc, and CI runs ./maintainer-tools/ci/run_task.sh stable at .github/workflows/rust.yml L43-44. At the pin, cargo test --quiet reports 137 library tests and 7 doc tests, all passed, exit 0. Deleting only && args.len() == 2 at L817 leaves that command green: the mutant reports the same 137 + 7 = 144 passed, exit 0. The mutant then panics on mr({pk_mr(shrincs(K))}) at L818 with index out of bounds: the len is 1 but the index is 1, where the pin returns the unexpected-format error; and it accepts mr({pk_mr(A),pk_mr(B),pk_mr(C)}) as MrTree::combine(A,B), silently discarding C, so the parsed descriptor''s display string, checksum and merkle_root are exactly those of mr({pk_mr(A),pk_mr(B)}), with two leaves instead of three.'
targets:
- PIN-R1-net-miniscript
claimed_severity: informational
severity_argument: 'policy/severity.yaml informational row: clarity, documentation, test coverage or style, with no known effect on any property. The pinned parser refuses one-child and three-child brace nodes correctly and the documented suite is green. The claim is a coverage gap: the suite pins only the accepting arm of the arity comparison, so a change that removes the comparison would keep every documented check green while turning a refused descriptor into a process panic or into a descriptor that silently omits a written spending path.'
assumptions: 'The documented tests are those run by cargo test with default features at the pinned commit, the same definition used by the existing findings on this pin (148 runs): justfile L35 and L38-39, with CI at .github/workflows/rust.yml L43-44. The tree was copied whole; a separate copy differs only by deleting the nine characters && args.len() == 2 at mr.rs L817 (mutation.diff in the evidence). Both copies were run in rust:1.100.0-slim with --network none, CARGO_NET_OFFLINE=true against a local copy of the registry, and CARGO_TARGET_DIR outside the tree: cargo test --quiet reported 137 + 7 = 144 passed, 0 failed, exit 0 for both, and cargo test --quiet --all-targets --all-features reported 151 passed, 0 failed, exit 0 for both. The justfile''s first variant at L34 passes --features with no value, which cargo 1.100 rejects before compiling, in both copies; that is a pre-existing defect of that one line and is why the evidence uses the default-feature command at L35 that the existing findings on this pin use. The counterexamples were run as a separate integration test added under tests/ to two further copies of the pin and the mutant, so the mutation and the suite runs are independent: it calls Descriptor::<DescriptorPublicKey>::from_str on mr({A}), mr({A,B}) and mr({A,B,C}) with A, B, C the 48-byte keys 0x01.., 0x02.. and 0x03.. repeated 48 times (mr.rs L1154 builds the same keys in the crate''s own tests), and catches the panic. No fixture or vector list was edited.'
evidence: 'Pinned at 5365f5e14b8cd98ed564e226441faf93ed03565c (PIN-R1-net-miniscript). src/descriptor/mr.rs L812-824: ''fn from_tree(tree: &expression::Tree) -> Result<Self, Error> {'' ''match tree {'' ''expression::Tree { name, args } if !name.is_empty() && args.is_empty() => {'' ''Ok(MrTree::leaf(MrLeaf::from_str(name)?))'' ''}'' ''expression::Tree { name, args } if name.is_empty() && args.len() == 2 => {'' ''Ok(MrTree::combine(Self::from_tree(&args[0])?, Self::from_tree(&args[1])?))'' ''}'' ''_ => Err(Error::Unexpected('' ''"unknown format for the script tree while parsing a P2MR descriptor".to_string(),'' '')),'' ''}'' ''}''. L782-787: ''pub fn height(&self) -> usize {'' ''match self {'' ''MrTree::Leaf(..) => 0,'' ''MrTree::Branch(left, right) => 1 + core::cmp::max(left.height(), right.height()),'' ''}'' ''}''. L919-928: ''pub fn new(tree: MrTree) -> Result<Self, Error> {'' ''match tree.height() {'' ''0 => Err(Error::Unexpected('' ''"a P2MR tree of a single leaf is spendable by anyone: use two leaves or more"'' ''.to_string(),'' '')),'' ''h if h > MR_MAX_DEPTH => Err(Error::MaxRecursiveDepthExceeded),'' ''_ => Ok(Mr { tree, phantom: PhantomData }),'' ''}'' ''}''. L1087-1101: ''impl<Pk: FromStrKey> FromStr for Mr<Pk> {'' ... ''fn from_str(s: &str) -> Result<Self, Self::Err> {'' ''let desc_str = verify_checksum(s)?;'' ''expression::check_valid_chars(desc_str)?;'' ''if desc_str.len() > 4 && desc_str.starts_with("mr(") && desc_str.ends_with('')'') {'' ''let (tree, rest) ='' ''expression::Tree::from_slice_delim(&desc_str[3..desc_str.len() - 1], 1, ''{'')?;'' ''if rest.is_empty() {'' ''return Mr::new(MrTree::from_tree(&tree)?);'' ''}'' ''}'' ''Err(Error::Unexpected("invalid P2MR descriptor".to_string()))'' ''}'' ''}''. src/descriptor/mod.rs L1008-1009: ''} else if s.starts_with("mr(") {'' ''Ok(Descriptor::Mr(Mr::from_str(s)?))''. src/expression/mod.rs L151-176: ''Found::LBracket(n) => {'' ''let mut ret = Tree { name: &sl[..n], args: vec![] };'' ... ''let (arg, new_sl) = Tree::from_slice_delim(sl, depth + 1, delim)?;'' ''ret.args.push(arg);'' ... ''match new_sl.as_bytes()[0] {'' ''b'','' => {}'' ''last_byte => {'' ''if last_byte == closing_delim(delim) as u8 {'' ''break;'' ... ''Ok((ret, sl))''. For a brace string the bracket is at offset 0, so name is the empty slice and args holds one element per comma-separated child. justfile L33-39: ''sane: fmt-check lint'' ''cargo test --quiet --all-targets --no-default-features --features > /dev/null || exit 1'' ''cargo test --quiet --all-targets > /dev/null || exit 1'' ''cargo test --quiet --all-targets --all-features > /dev/null || exit 1'' '''' ''# doctests don''t get run from workspace root with `cargo test`.'' ''cargo test --quiet --doc || exit 1''. .github/workflows/rust.yml L43-44: ''- name: "Run test script"'' ''run: ./maintainer-tools/ci/run_task.sh stable''. Tests: mr.rs L1245 ''Desc::from_str(&format!("mr({{pk_mr(shrincs({})),pk(A)}})", shrincs(1))).unwrap_err();'' (two children, right child pk(A)), L1249-1260 builds mr({{pk_mr(shrincs(1)),{{pk_mr(hybrid(2,3)),pk_mr(p521(4))}}}}) with two top-level children and a two-child nested brace, L1350 uses two children, L1630-1640 uses two top-level children and a two-child nested brace, and L1697-1706 uses two children. L1243 ''Desc::from_str(&format!("mr(pk_mr(shrincs({})))", shrincs(1))).unwrap_err();'' is a leaf; L1244 ''Desc::from_str("mr()").unwrap_err();'' exits at mr.rs L1093. Reproduced with docker run --rm --network none -v tree:/w -v registry:/cargo -w /w/pin -e CARGO_HOME=/cargo -e CARGO_NET_OFFLINE=true rust:1.100.0-slim cargo test --quiet: the pin printed ''test result: ok. 137 passed; 0 failed'' and ''test result: ok. 7 passed; 0 failed; 2 ignored'', exit 0; the mutant, whose only change is the L817 deletion, printed the same two lines, exit 0. The all-features run printed ''test result: ok. 151 passed; 0 failed'' on both. Probe (separate copy, tests/probe_mr.rs, catch_unwind around Descriptor::<DescriptorPublicKey>::from_str): pin, mr({A}) => ''OUTCOME: Err(unexpected «unknown format for the script tree while parsing a P2MR descriptor»)''; mutant, mr({A}) => ''thread ''probe'' panicked at src/descriptor/mr.rs:818:85: index out of bounds: the len is 1 but the index is 1'' and ''OUTCOME: PANIC''. Pin and mutant both parse mr({A,B}) as ''leaves: 2'' with ''merkle_root: e414a7d80bd265aaf42704aa12753a21cb210d8ed20251fc12793c61590309e1'' and display checksum ''#pv3a2fkn''. Pin, mr({A,B,C}) => the same unexpected-format error; mutant, mr({A,B,C}) => ''OUTCOME: Ok'', ''leaves: 2'', the same merkle_root and the same display and checksum as mr({A,B}), so the third leaf is silently discarded. Full outputs are in evidence/run-output.txt.'
finder_confidence: 0.78
prior_art: 'Screened findings, reviews, coverage notes and the graveyard on main for MrTree::from_tree, args.len() == 2, the script-tree error string, from_slice_delim and from_tree, and the 1,394-record open-PR corpus for MrTree, args.len, mr({ and script tree. FND-004240 quotes this line but claims a different defect: that the public expression::Tree::from_str and FromTree for Mr cannot reach MrTree::from_tree at all because they parse with round brackets, so Descriptor::Mr is unreachable through the AST pipeline; it makes no claim that the arity conjunct is unexercised and does not mutate it. GRV-006596 answers TASK-025005 about the pinned parser''s behaviour on mr({}), mr({A}) and mr({A,B,C}) at root and nested depth and confirms each returns Err; it makes no claim about the test suite, proposes no mutation and reads no consequence, and the public mr( path it describes is the one used here. GRV-009339 answers that Mr::from_tree delegates to MrTree::from_tree and rejects pre-parsed leaves with arguments, and records it as already known in FND-004240. GRV-005487 is a null result that no slice in Mr::from_str can panic on malformed strings; it does not consider a mutant of the arity comparison, where the panic is in the recursion rather than in the string slicing. On the same pin FND-005481 is the same mutation-survives-the-suite shape for verify_p2mr_commitment at mr.rs L857 and MuxLeaf::key_from_tree at mux.rs L491, and was accepted; neither is this arm. FND-004834, FND-004844, FND-004769 and FND-005976 use mr.rs L693, L707 and L717, mux.rs L264, L461 and L505, psbt/finalizer.rs L401, L417, L420 and L423, and don''t touch L817. FND-004370, FND-010387, FND-002794 and FND-001996 use other lines. The open-PR corpus has no record reporting this conjunct as unexercised or its deletion as panicking or shortening a tree; the only ''mr('' parsing records are TASK-003406 (#4312, #2955) about nesting depth.'
task: unsolicited-finding
lease: LSE-023647
---

# No rust-miniscript-dev test parses an mr() brace node with one or three children, so deleting MrTree::from_tree's two-argument check turns a rejected descriptor into a panic or a silently shortened tree

### What the text says

A P2MR descriptor is `mr(<script tree>)`, and the script tree is written with braces: each `{L,R}` is a branch and every other token is a leaf. `MrTree::from_tree` converts the parsed expression tree into that structure:

```rust
fn from_tree(tree: &expression::Tree) -> Result<Self, Error> {
    match tree {
        expression::Tree { name, args } if !name.is_empty() && args.is_empty() => {
            Ok(MrTree::leaf(MrLeaf::from_str(name)?))
        }
        expression::Tree { name, args } if name.is_empty() && args.len() == 2 => {
            Ok(MrTree::combine(Self::from_tree(&args[0])?, Self::from_tree(&args[1])?))
        }
        _ => Err(Error::Unexpected(
            "unknown format for the script tree while parsing a P2MR descriptor".to_string(),
        )),
    }
}
```

A brace node has an empty name (the text inside `mr(...)` starts with `{`), so it must have exactly two children to be a branch. `Mr::from_str` is the public path that reaches this function: `Descriptor::from_str` sends any string starting with `mr(` to it (`src/descriptor/mod.rs` L1008-1009), it parses the body with `expression::Tree::from_slice_delim(..., '{')` at L1095, and it calls `MrTree::from_tree` at L1097. The brace parser gives one `{A,B,C}` node one empty name and three arguments (`src/expression/mod.rs` L151-176), so the arity comparison is what refuses one-child and three-child branches before L818 indexes `args[1]`.

### The issue

Every `mr({...})` descriptor in the documented tests has exactly two children:

- `src/descriptor/mr.rs` L1245 (the `invalid` test) parses `mr({pk_mr(shrincs(1)),pk(A)})` and expects an error. The error comes from `MrLeaf::from_str("pk")` in the right child, after the two-child arm has been taken.
- L1251 (the `descriptor` test) parses `mr({pk_mr(shrincs(1)),{pk_mr(hybrid(2,3)),pk_mr(p521(4))}})`: two top-level children and a two-child nested brace.
- L1350 (`psbt_update_and_finalize`) parses `mr({pk_mr(shrincs(1)),pk_mr(p521(2))})`: two children.
- L1631 (`secp256k1_hybrid_descriptor_and_weights`) parses `mr({pk_mr(hybrid(...)),{pk_mr(p521(...)),multi_mr(...)}})`: two top-level children and a two-child nested brace.
- L1698 (`secp256k1_hybrid_psbt_finalize`) parses `mr({pk_mr(hybrid(...)),multi_mr(...)})`: two children.

The other malformed-descriptor cases do not reach the branch arm: L1243 `mr(pk_mr(shrincs(1)))` is a leaf (non-empty name, no arguments), and L1244 `mr()` fails the `desc_str.len() > 4` test at L1093 before the body is parsed. `grep -rn "mr({"` over `src`, `tests`, `examples`, `bitcoind-tests` and `fuzz` finds no other site.

So the false arm of `args.len() == 2` is never taken for a brace node. The `_` arm is reached, but by named nodes with arguments such as L1243's `pk_mr(...)`, not by a brace node of the wrong arity.

Deleting only `&& args.len() == 2` at L817 therefore changes no documented result. `cargo test --quiet` reports 137 library tests and 7 doc tests, all passed, exit 0, at the pin and in the mutant. The `--all-targets --all-features` run reports 151 passed and 0 failed in both.

### The counterexample

Two descriptors reach the branch arm with the wrong number of children. With `A`, `B`, `C` the 48-byte keys `0x01…`, `0x02…`, `0x03…` repeated 48 times (the crate's own tests build keys this way at L1154), the probe calls `Descriptor::<DescriptorPublicKey>::from_str`:

- `mr({pk_mr(shrincs(A))})` — one child.
  - Pin: the arity comparison is false and the `_` arm returns `unexpected «unknown format for the script tree while parsing a P2MR descriptor»`.
  - Mutant: the arm is taken, `args[0]` is parsed, and L818 evaluates `args[1]` on a one-element vector: `panicked at src/descriptor/mr.rs:818:85: index out of bounds: the len is 1 but the index is 1`.
- `mr({pk_mr(shrincs(A)),pk_mr(shrincs(B)),pk_mr(shrincs(C))})` — three children.
  - Pin: the same unexpected-format error.
  - Mutant: `MrTree::combine(A,B)` is built and `Mr::new` accepts it, because its height is 1. The parse succeeds with two leaves, and the descriptor's display string with checksum `#pv3a2fkn` and its `merkle_root` of `e414a7d8…09e1` are exactly those of `mr({pk_mr(shrincs(A)),pk_mr(shrincs(B))})`. `C` is silently discarded.

### Does it matter

Informational. The pinned parser is correct: one-child and three-child brace nodes are refused with a clear error, and no accepted or rejected signature changes today. The gap is that the suite pins only the accepting arm of the arity comparison. A later edit that drops `args.len() == 2` would keep every documented check green, and a malformed descriptor would either crash the parser on a one-child brace or, worse, parse a three-child brace into a tree that has silently dropped the third leaf. In the second case the resulting output key and checksum are those of a descriptor the user did not write, so a spending path the user wrote would be absent from the address.

### How it was found

A read-only subagent audit of the miniscript pin proposed the `MrTree::from_tree` arity check. The main agent re-read `src/descriptor/mr.rs` L776-790, L812-824, L1087-1101, `src/descriptor/mod.rs` L1000-1014 and `src/expression/mod.rs` L127-191, enumerated every `mr({...})` site in the crate and every caller of `MrTree::from_tree`, then ran the documented suite on two full copies that differ only by the L817 deletion and ran a probe integration test against two further copies. The suite and probe outputs are in `evidence/run-output.txt`.

### Duplicate check

- **FND-004240** (same pin): reads the same line but claims the public `FromTree` for `Mr` is unreachable because `expression::Tree::from_str` parses with round brackets. That is a functional claim about the AST entry point; it says nothing about the arity conjunct being unexercised and proposes no mutation.
- **GRV-006596**: answers TASK-025005 that the pinned `MrTree::from_tree` rejects `mr({})`, `mr({A})`, `mr({A,B,C})` and named brace nodes at root and nested depth. It records the pinned *behaviour*, proposes no mutation and makes no claim about the test suite or any consequence; this finding is the coverage and mutation claim it does not make.
- **GRV-009339**: answers that `Mr::from_tree` delegates to `MrTree::from_tree` and rejects pre-parsed leaves with arguments, and calls it already known in FND-004240.
- **GRV-005487**: a null result that no slice in `Mr::from_str` can panic on malformed strings. The mutant's panic is in the recursion at L818, not in the string slicing.
- **FND-005481** (same pin, accepted): the same mutation-survives-the-suite shape for `verify_p2mr_commitment` at `mr.rs` L857 and `MuxLeaf::key_from_tree` at `mux.rs` L491. Neither is this arm.
- **FND-004834 / FND-004844 / FND-004769 / FND-005976**: use `mr.rs` L693, L707, L717, `mux.rs` L264, L461, L505 and `psbt/finalizer.rs` L401, L417, L420, L423. None touches L817.
- **FND-004370 / FND-010387 / FND-002794 / FND-001996**: other lines in `mr.rs`, `mux.rs` and key parsing.
- Open-PR corpus (1,394 records): no record reports this conjunct as unexercised or its deletion as panicking or shortening a tree. The only `mr(` parsing records are #4312 and #2955 (TASK-003406) about nesting depth.

### Words I introduce

None.

### Where

All references are to `shrincsnet/rust-miniscript-dev` at `5365f5e14b8cd98ed564e226441faf93ed03565c` (`PIN-R1-net-miniscript`).

- `src/descriptor/mr.rs` L782-787 (`height`), L812-824 (`MrTree::from_tree`), L919-928 (`Mr::new`), L1087-1101 (`Mr::from_str`), L1243-1245, L1249-1260, L1350, L1630-1640, L1697-1706 (tests), L1154 (key helper).
- `src/descriptor/mod.rs` L1000-1014 (`Descriptor::from_str`).
- `src/expression/mod.rs` L127-191 (`Tree::from_slice_delim`).
- `justfile` L33-39; `.github/workflows/rust.yml` L43-44.
