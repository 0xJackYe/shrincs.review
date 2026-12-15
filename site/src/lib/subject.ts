// What a finding is about, in a reader's terms. The review covers the SHRINCS specification and also the things
// around it (the script-integration draft, the deployed test network software, independent implementations), and a
// reader who only cares about the scheme has to be able to tell them apart at a glance. The subject is derived
// from the baseline pins a finding's targets point at, never typed by hand.

export const SUBJECTS = {
  spec: {
    label: "SHRINCS specification",
    core: true,
    about: "the SHRINCS specification text (SHRINCS.md, the content of the BIP draft) or its state guidance",
  },
  reference: {
    label: "Reference implementation and vectors",
    core: true,
    about: "the reference implementation or the official test vectors that ship with the SHRINCS specification",
  },
  analysis: {
    label: "Security analysis and proofs",
    core: true,
    about: "the published security analysis or the formal proofs of SHRINCS",
  },
  integration: {
    label: "CHECKSIGMUX draft",
    core: false,
    about: "the CHECKSIGMUX draft (tapscript leaf version 0xc2), a separate proposal for how Bitcoin script verifies SHRINCS signatures",
  },
  deployed: {
    label: "SHRINCSNET software",
    core: false,
    about: "the SHRINCSNET test network software (node, wallet, descriptor library), which deploys SHRINCS",
  },
  "third-party": {
    label: "Independent implementations",
    core: false,
    about: "an independent implementation of SHRINCS that the SHRINCS authors do not maintain",
  },
  related: {
    label: "Related work",
    core: false,
    about: "related work that is recorded for context and is not part of SHRINCS",
  },
} as const;
export type SubjectKey = keyof typeof SUBJECTS;
export const SUBJECT_KEYS = Object.keys(SUBJECTS) as SubjectKey[];

/** The key of a baseline pin: the part of its identifier after `PIN-R<n>-` or `PIN-EXT-` ("PIN-R1-net-node" -> "net-node"). */
export function pinKey(pinId: string): string | null {
  return /^PIN-(?:R\d+|EXT)-(.+)$/.exec(pinId)?.[1] ?? null;
}

/** The subject a baseline pin key belongs to, or null for a key this table does not know. */
export function subjectOfPinKey(key: string): SubjectKey | null {
  if (key === "bip" || key === "bip-src" || key === "bip-pr" || key === "bip-snapshot") return "spec";
  if (key === "bip-impl" || key === "bip-vectors") return "reference";
  if (key === "sa" || key.startsWith("sa-") || key.startsWith("libshrincs")) return "analysis";
  if (key === "csm") return "integration";
  if (key.startsWith("net-")) return "deployed";
  if (key.startsWith("impl-") || key.startsWith("famB-") || key.startsWith("famC-") || key.startsWith("ext-")) return "third-party";
  if (key.startsWith("rel-")) return "related";
  return null;
}

/**
 * The subjects of a finding, in the order of SUBJECTS. Each target counts: a pin directly, any other node through
 * the pins it cites (`pinsOfNode`). A finding often cites the specification as background while it targets
 * something else, so its own pins are used only when the targets name no pin at all.
 */
export function subjectsOf(targets: readonly string[], ownPins: readonly string[], pinsOfNode: (id: string) => readonly string[]): SubjectKey[] {
  const fromPins = (pins: readonly string[]) => pins.map((p) => pinKey(p)).map((k) => (k === null ? null : subjectOfPinKey(k))).filter((s): s is SubjectKey => s !== null);
  const viaTargets = targets.flatMap((t) => fromPins(pinKey(t) !== null ? [t] : pinsOfNode(t)));
  const found = new Set(viaTargets.length > 0 ? viaTargets : fromPins(ownPins));
  return SUBJECT_KEYS.filter((k) => found.has(k));
}

/** True when at least one subject is SHRINCS itself (specification, reference code, analysis). */
export const isCore = (subjects: readonly SubjectKey[]) => subjects.some((s) => SUBJECTS[s].core);

/** "a, b and c" from the `about` phrases of the subjects. */
export function aboutSentence(subjects: readonly SubjectKey[]): string {
  const parts = subjects.map((s) => SUBJECTS[s].about);
  if (parts.length <= 1) return parts[0] ?? "";
  return `${parts.slice(0, -1).join("; ")}; and ${parts[parts.length - 1]}`;
}
