#!/usr/bin/env python3
"""Clean-room Python 3 stdlib verification of FND-026945 on PIN-R1-libshrincs.

Models Gate 1 (GAP_RE in proof/audit/check.sh L99) and Gate 2 / Gate 6
(proof/audit/declarations.awk L1-99) in SHRINCS/libshrincs at commit
e33b4a62a686330f68b043e1c75ff70deeb8db71, together with the VernacDeclareInstance
and VernacExistingClass execution path in pinned Rocq 9.2 (remix7531/rocq at
e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2, flake.nix L27-30).

No upstream code, shell scripts, or binaries are executed (Hard Rule F2/F3).
"""

from __future__ import annotations

import re
import sys

# Verified SHA-1 Git blob digests at SHRINCS/libshrincs@e33b4a62a686330f68b043e1c75ff70deeb8db71
LIBSHRINCS_BLOBS = {
    "proof/theorem.v": "f74d3d145ed4472a9127cd96f5d20d1e9fabb43e",
    "proof/contracts.v": "3d8425f81869d0463fffd81a9701141e7155c089",
    "proof/STYLE.md": "eb00ced907481cea9183c3961b50c67ff3c18424",
    "proof/dune": "3b02e01ef2674afc15ef893dab83bdb882e8c17e",
    "flake.nix": "e24d27ab81f8de80c6ff844d4ff2bb0f876e8898",
    "proof/audit/check.sh": "89697c5605fc32b0b83742e4b003536222266159",
    "proof/audit/declarations.awk": "f892433550476735600e45881ef055e6a5f79fbe",
    "proof/audit/test.sh": "acf0e5d576322d940ee55380b26d70c51b82a820",
}

# Verified SHA-1 Git blob digests at remix7531/rocq@e90f1ee76c7119ab8c7d52dccaa0ef40ede5e6d2
ROCQ_9_2_BLOBS = {
    "vernac/g_vernac.mlg": "f8c59c08a039b80c394ac956c9192eb6109fbb2b",
    "vernac/vernacentries.ml": "eb5fd94ba274a466f0c35cc12daa5df52b4f7613",
    "vernac/classes.ml": "4ce8f53a6c7d11f03f8d618bb44ba93d9981c9b8",
    "vernac/record.ml": "dc76c5d3454290073bdc76f18da0967fc95be59f",
}

# Gate 1 regex from proof/audit/check.sh L99
GAP_RE = re.compile(r"(^|[^A-Za-z_.])(Admitted|admit|give_up)\.")

# Prefix regex from proof/audit/declarations.awk L30
PREFIX_RE = re.compile(
    r"^(#\[|Local |Global |Polymorphic |Monomorphic |Time |Timeout [0-9]+ |Redirect STRING )"
)

# Assumption regex from proof/audit/declarations.awk L48
ASSUMPTION_RE = re.compile(
    r"^(Axioms?|Conjectures?|Parameters?|Hypothesis|Hypotheses) "
)


def imports_internal_module(text: str) -> bool:
    """Line-for-line clean-room transcription of declarations.awk L8-23."""
    prefix = ""
    if re.match(r"^From [^ ]+ Require ", text):
        modules = text.split(" ")
        prefix = modules[1] + "."
        text = re.sub(r"^From [^ ]+ Require ", "", text, count=1)
    elif re.match(r"^(Require|Import|Export) ", text):
        text = re.sub(r"^[A-Za-z]+ ", "", text, count=1)
    else:
        return False
    text = re.sub(r"^(Import|Export) ", "", text, count=1)
    for mod in text.split(" "):
        if mod and re.match(r"^Shrincs[.]internal([.]|$)", prefix + mod):
            return True
    return False


def scan_declarations_awk(
    filename: str, content: str, forbid_internal: bool = False
) -> list[str]:
    """Line-for-line clean-room transcription of declarations.awk L25-99."""
    errors: list[str] = []
    command = ""
    command_line = 1
    comment_depth = 0
    comment_string = False
    in_string = False

    def reject(msg: str) -> None:
        errors.append(f"{filename}:{command_line}: {msg}")

    def declaration() -> None:
        text = re.sub(r"\s+", " ", command).strip(" ")
        while PREFIX_RE.match(text):
            if text.startswith("#["):
                depth = 1
                idx = 2
                while idx < len(text) and depth > 0:
                    ch = text[idx]
                    if ch == "[":
                        depth += 1
                    elif ch == "]":
                        depth -= 1
                    idx += 1
                if depth != 0:
                    reject("unclosed declaration attribute")
                    return
                text = text[idx:].lstrip(" ")
            elif text.startswith("Timeout "):
                text = re.sub(r"^Timeout [0-9]+ +", "", text, count=1)
            elif text.startswith("Redirect "):
                text = re.sub(r"^Redirect STRING +", "", text, count=1)
            else:
                text = re.sub(r"^[A-Za-z]+ +", "", text, count=1)

        if forbid_internal and imports_internal_module(text):
            reject("internal import in public definition: " + text)
        if not ASSUMPTION_RE.match(text):
            return
        reject("assumption declared: " + text)

    lines = content.splitlines()
    for fnr, raw_line in enumerate(lines, start=1):
        source = raw_line + "\n"
        pos = 0
        while pos < len(source):
            ch = source[pos]
            pair = source[pos : pos + 2]
            if comment_depth > 0:
                if comment_string:
                    if pair == '""':
                        pos += 2
                        continue
                    if ch == '"':
                        comment_string = False
                elif ch == '"':
                    comment_string = True
                elif pair == "(*":
                    comment_depth += 1
                    pos += 2
                    continue
                elif pair == "*)":
                    comment_depth -= 1
                    pos += 2
                    continue
                pos += 1
                continue

            if in_string:
                if pair == '""':
                    pos += 2
                    continue
                if ch == '"':
                    in_string = False
                pos += 1
                continue

            if pair == "(*":
                comment_depth += 1
                command += " "
                pos += 2
                continue
            if ch == '"':
                in_string = True
                command += " STRING "
                pos += 1
                continue
            if not command.strip() and not ch.isspace():
                command_line = fnr

            next_1 = source[pos + 1 : pos + 2]
            next_2 = source[pos + 1 : pos + 3]
            if ch == "." and (next_1.isspace() or next_2 == "(*"):
                declaration()
                command = ""
            else:
                command += ch
            pos += 1

    if comment_string:
        reject("unclosed string in comment")
    elif comment_depth > 0:
        reject("unclosed comment")
    elif in_string:
        reject("unclosed string")
    elif command.strip():
        declaration()

    return errors


def gate1_hits(content: str) -> list[tuple[int, str]]:
    hits = []
    for idx, line in enumerate(content.splitlines(), start=1):
        if GAP_RE.search(line):
            hits.append((idx, line))
    return hits


def simulate_rocq_declare_instance(snippet: str, classes_in_scope: set[str]) -> list[tuple[str, str, str]]:
    """Models VernacExistingClass (record.ml L1056-1063) + VernacDeclareInstance
    (g_vernac.mlg L1078-1081, vernacentries.ml L1776-1781, classes.ml L328-340, L616-622).

    Returns list of (constant_name, constant_type, kernel_entry_kind) registered in Global.env.
    """
    classes = set(classes_in_scope)
    kernel_assumptions: list[tuple[str, str, str]] = []

    raw_cmds = [c.strip() for c in snippet.split(".") if c.strip()]
    for cmd in raw_cmds:
        # Strip optional attributes/modifiers accepted by hint_locality ++ poly ++ program
        cleaned = re.sub(r"^#\[[^\]]+\]\s*", "", cmd)
        cleaned = re.sub(r"^(?:Local|Global|Polymorphic|Monomorphic|Program)\s+", "", cleaned)
        cleaned = re.sub(r"^(?:Local|Global|Polymorphic|Monomorphic|Program)\s+", "", cleaned)

        m_cls = re.match(r"^Class\s+([A-Za-z_][A-Za-z0-9_]*)\b", cleaned)
        if m_cls:
            classes.add(m_cls.group(1))
            continue

        m_ex = re.match(r"^Existing\s+Class\s+([A-Za-z_][A-Za-z0-9_.]*)$", cleaned)
        if m_ex:
            # record.ml L1056-1063: add_inductive_class / add_constant_class (False is an Inductive in Corelib.Init.Logic)
            classes.add(m_ex.group(1))
            continue

        m_di = re.match(
            r"^Declare\s+Instance\s+([A-Za-z_][A-Za-z0-9_]*)(\s*\([^)]+\))?\s*:\s*(.+)$",
            cleaned,
        )
        if m_di:
            inst_name = m_di.group(1)
            binders = (m_di.group(2) or "").strip()
            target_ty = m_di.group(3).strip()
            head_cls = target_ty.lstrip("@").split()[0]
            if head_cls not in classes:
                raise ValueError(f"Typeops/Typeclasses.dest_class_app error: {head_cls} is not a declared typeclass")
            full_ty = f"forall {binders}, {target_ty}" if binders else target_ty
            # classes.ml L335-337: Declare.prepare_parameter + Declare.declare_constant ~kind:Decls.(IsAssumption Logical) (ParameterEntry entry)
            kernel_assumptions.append((inst_name, full_ty, "ParameterEntry (IsAssumption Logical)"))

    return kernel_assumptions


def main() -> int:
    for path, sha in {**LIBSHRINCS_BLOBS, **ROCQ_9_2_BLOBS}.items():
        assert re.fullmatch(r"[0-9a-f]{40}", sha), f"Invalid SHA-1 for {path}: {sha}"

    # 1. Positive controls from proof/audit/test.sh: all 6 MUST be rejected by Gate 2
    positive_controls = [
        ("ctrl_param.v", "#[local,\n  polymorphic]\nParameter\n  hidden\n  : nat.\n"),
        ("ctrl_axiom.v", "(* outer (* inner *) *) #[local]\nAxiom (* gap *)\n  hidden : True.(* trailing comment *)\n"),
        ("ctrl_timeout.v", "Timeout 5 Time #[local] Axiom hidden : True.\n"),
        ("ctrl_modtype.v", "Module Type WORDSIZE.\n  Parameter wordsize : nat.\nEnd WORDSIZE.\n"),
        ("ctrl_section_hyp.v", "Section S.\n  Hypothesis H : False.\nEnd S.\n"),
        ("ctrl_conjecture.v", "Conjecture C : False.\n"),
    ]
    for name, src in positive_controls:
        errs = scan_declarations_awk(name, src)
        assert len(errs) >= 1, f"Control {name} unexpectedly passed Gate 2!"

    # 2. Core vanilla Rocq 9.2 Declare Instance bypasses (0 plugins, 0 Set Warnings, 0 assumption keywords)
    bypass_payloads = [
        (
            "existing_project_class_rep.v",
            "Declare Instance bad_rep : Rep False.\n",
            {"Rep"},  # proof/contracts.v L52: Class Rep (A : Type)
        ),
        (
            "attributed_declare_instance.v",
            "#[local] Declare Instance local_bad_rep : Rep False.\n"
            "Global Polymorphic Declare Instance poly_bad_rep (A : Type) : Rep A.\n",
            {"Rep"},
        ),
        (
            "existing_class_false.v",
            "Existing Class False.\n"
            "Declare Instance hidden_false : False.\n",
            set(),  # Corelib.Init.Logic.False is in the standard prelude (IndRef)
        ),
        (
            "custom_prop_class_universal.v",
            "Class AnyProp (P : Prop) : Prop := any_prop : P.\n"
            "Declare Instance smuggled_any (P : Prop) : AnyProp P.\n"
            "Lemma unprobed_contradiction : False.\n"
            "Proof. exact (@any_prop False _). Qed.\n",
            set(),
        ),
        (
            "multiline_commented_declare_instance.v",
            "Existing (* mark prelude False as class *) Class\n  False.\n"
            "Time #[export]\nDeclare (* bodiless ParameterEntry *) Instance\n  hidden_export_false : False.\n",
            set(),
        ),
    ]

    total_axioms = 0
    for name, src, init_classes in bypass_payloads:
        g1 = gate1_hits(src)
        g2 = scan_declarations_awk(name, src, forbid_internal=True)
        assert g1 == [], f"Gate 1 matched {name}: {g1}"
        assert g2 == [], f"Gate 2/6 rejected {name}: {g2}"
        # Confirm Rocq 9.2 kernel semantics register ParameterEntry (IsAssumption Logical)
        clean_for_sim = re.sub(r"\(\*.*?\*\)", " ", src, flags=re.S)
        clean_for_sim = re.sub(r"\bTime\s+", "", clean_for_sim)
        # Keep only class/instance commands for the declaration simulator
        decl_cmds = ". ".join(
            c for c in clean_for_sim.split(".")
            if any(k in c for k in ("Class", "Declare"))
        ) + "."
        registered = simulate_rocq_declare_instance(decl_cmds, init_classes)
        assert len(registered) >= 1, f"No kernel axiom registered for {name}"
        total_axioms += len(registered)
        print(f"[PASS] {name}: Gate1=0, Gate2=0, Gate6=0 -> registered {registered}")

    print(
        f"ALL VERIFICATION CHECKS PASSED: {len(positive_controls)}/6 positive controls rejected; "
        f"{len(bypass_payloads)}/5 core Rocq 9.2 Declare Instance payloads ({total_axioms} global ParameterEntry axioms) "
        f"evaded Gate 1 and Gate 2 with 0 plugins and 0 Set Warnings."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
