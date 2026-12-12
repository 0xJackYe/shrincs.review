// What a finding is about (site/src/lib/subject.ts): pin keys to subjects, and a finding's subjects from its targets.
import { describe, expect, it } from "vitest";
import { SUBJECTS, aboutSentence, isCore, pinKey, subjectOfPinKey, subjectsOf } from "../src/lib/subject.ts";

const nodePins: Record<string, string[]> = {
  "SPC-fxmss-shapes": ["PIN-R1-bip"],
  "SPC-checksigmux-0xc2": ["PIN-R0-csm"],
  "CON-checksigmux": [],
};
const pinsOfNode = (id: string) => nodePins[id] ?? [];

describe("pinKey and subjectOfPinKey", () => {
  it("reads the key after the baseline", () => {
    expect(pinKey("PIN-R1-net-node")).toBe("net-node");
    expect(pinKey("PIN-R0-bip")).toBe("bip");
    expect(pinKey("SPC-budget")).toBeNull();
  });
  it("sorts every kind of pin", () => {
    expect(subjectOfPinKey("bip")).toBe("spec");
    expect(subjectOfPinKey("bip-pr")).toBe("spec");
    expect(subjectOfPinKey("bip-impl")).toBe("reference");
    expect(subjectOfPinKey("bip-vectors")).toBe("reference");
    expect(subjectOfPinKey("sa")).toBe("analysis");
    expect(subjectOfPinKey("sa-lean-2")).toBe("analysis");
    expect(subjectOfPinKey("libshrincs")).toBe("analysis");
    expect(subjectOfPinKey("csm")).toBe("integration");
    expect(subjectOfPinKey("net-wallet")).toBe("deployed");
    expect(subjectOfPinKey("impl-yuvadm")).toBe("third-party");
    expect(subjectOfPinKey("famB-spec")).toBe("third-party");
    expect(subjectOfPinKey("rel-golf")).toBe("related");
    expect(subjectOfPinKey("unknown")).toBeNull();
  });
});

describe("subjectsOf", () => {
  it("takes the subject from the targets, not from the pins cited as background", () => {
    // A finding against the CHECKSIGMUX draft that also quotes SHRINCS.md is not a finding about the specification.
    const s = subjectsOf(["SPC-checksigmux-0xc2", "CON-checksigmux"], ["PIN-R0-csm", "PIN-R0-bip"], pinsOfNode);
    expect(s).toEqual(["integration"]);
    expect(isCore(s)).toBe(false);
  });
  it("follows a specification section to its pin", () => {
    const s = subjectsOf(["SPC-fxmss-shapes"], [], pinsOfNode);
    expect(s).toEqual(["spec"]);
    expect(isCore(s)).toBe(true);
  });
  it("counts a pin that is itself a target, and lists subjects in table order", () => {
    expect(subjectsOf(["PIN-R1-net-node", "SPC-checksigmux-0xc2", "SPC-fxmss-shapes"], [], pinsOfNode)).toEqual(["spec", "integration", "deployed"]);
  });
  it("falls back to the finding's own pins when the targets name none", () => {
    expect(subjectsOf(["CON-checksigmux"], ["PIN-R1-bip-impl"], pinsOfNode)).toEqual(["reference"]);
    expect(subjectsOf([], [], pinsOfNode)).toEqual([]);
  });
});

describe("aboutSentence", () => {
  it("joins the phrases", () => {
    expect(aboutSentence(["spec"])).toBe(SUBJECTS.spec.about);
    expect(aboutSentence(["spec", "integration"])).toBe(`${SUBJECTS.spec.about}; and ${SUBJECTS.integration.about}`);
    expect(aboutSentence([])).toBe("");
  });
});
