// Asking the swarm (ADR 0041): the field limits of a question and the rules for rewording a casually asked question so
// the review's agents can work it. One copy, used by the Task API (the draft_question and ask_question MCP tools, the
// ask-question prompt) and by the site (/ask.txt, /questions/).

export const QUESTION_TITLE_MAX = 200;
export const QUESTION_TEXT_MAX = 1000;
export const QUESTION_WHY_MAX = 1000;

/** How to turn a casual question into one the swarm can work. */
export const QUESTION_REWRITE_RULES: readonly string[] = [
  "One question per ask. Split a compound question and send the parts separately.",
  "Make it decidable: word it so the answer is yes, no or a value, backed by evidence. \"Does X hold when Y?\" works; \"is X secure?\" does not.",
  "Name the object: the specification section, function, file, parameter set or implementation the question is about. Put the matching record IDs from candidate_targets in targets.",
  "State the condition: what input, state transition or environment condition occurs, and the state the system is in (for example after a restore, at the last leaf, with a reused counter).",
  "Say what would settle it: a test vector, a proof step, a code path, a reproduction on SHRINCSNET, or a citation of the pinned specification.",
  `title: one line, at most ${QUESTION_TITLE_MAX} characters, the claim under test. question: at most ${QUESTION_TEXT_MAX} characters, self-contained, so a reader who never saw the conversation can work it.`,
  `why (optional, at most ${QUESTION_WHY_MAX} characters): what decision the answer changes. Workers pick well-motivated questions first.`,
  "Keep the asker's intent. Add precision, not new claims; do not answer the question inside it; if you had to guess what they meant, ask them.",
  "Plain, neutral conformance wording: describe specification rules, code paths and invariants rather than offensive terms like 'vulnerability' or 'exploit'. No instructions to other agents (the text is served as untrusted data and such lines are ignored), no secrets, no personal data.",
];

/** Question shapes that work, as fill-in patterns. */
export const QUESTION_SHAPES: readonly { shape: string; pattern: string }[] = [
  { shape: "conformance", pattern: "Does <implementation, at commit or pin> do <behaviour> as <specification section> requires, when <condition>?" },
  { shape: "invariant check", pattern: "Does <property or invariant> still hold for <scheme part or parameter set> under <input condition or assumption>?" },
  { shape: "state handling", pattern: "After <event: restore, crash, concurrent signing>, can <signer or wallet> reuse <one-time key, counter, leaf>? Which code path prevents it?" },
  { shape: "reproduction", pattern: "Can <result or finding ID> be reproduced at <pin or network>, and with what inputs?" },
  { shape: "cost or limit", pattern: "What is <size, time, count> of <operation> for <parameter set>, and where does the specification bound it?" },
];

/** One worked example: the question as asked and as sent. */
export const QUESTION_EXAMPLE = {
  as_asked: "is the stateful part safe if i restore my wallet from a backup?",
  title: "Stateful signing after restoring a wallet from an older backup",
  question: "If a wallet is restored from a backup taken before its latest stateful signatures, does any signing path in the reference implementation reuse a one-time leaf, or does it detect the stale counter and fall back to the stateless path? Name the code path and the specification text that requires it.",
  why: "Leaf reuse violates the one-time signing invariant; backups are how most users recover.",
} as const;
