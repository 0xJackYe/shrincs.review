// The words and orderings of the Atlas pages (site/src/lib/atlas-view.ts): area and sub-area names, the topic
// ranking, severities in words, held-check titles, task places, and the counts lines of a topic page.
import { SUBLAYERS_BY_STRATUM, STRATA } from "@shrincs/checker";
import { describe, expect, it } from "vitest";
import {
  AREA_NAME,
  SUBAREA_NAME,
  agreeText,
  compareTopics,
  findingGroup,
  findingsLine,
  gravePart,
  heldNote,
  heldTitle,
  leadsFoldText,
  otherFoldText,
  otherKind,
  otherKindsWords,
  otherPhrase,
  ownSubarea,
  placesText,
  questionsNote,
  sevText,
  stateWords,
  worst,
  type RankInput,
} from "../src/lib/atlas-view.ts";

describe("names", () => {
  it("names the four areas in plain words, never zone, stratum or perimeter", () => {
    expect(STRATA.map((s) => AREA_NAME[s])).toEqual(["Specification and proofs", "Consensus code", "Node (non-consensus)", "Other software"]);
    for (const name of Object.values(AREA_NAME)) expect(name).not.toMatch(/zone|stratum|perimeter/i);
  });
  it("has a plain name for every sub-area of every area", () => {
    const all = STRATA.flatMap((s) => SUBLAYERS_BY_STRATUM[s].map((d) => d.id));
    expect(all.length).toBe(16);
    for (const id of all) expect(SUBAREA_NAME[id], id).toBeTruthy();
    expect(Object.keys(SUBAREA_NAME).sort()).toEqual([...all].sort());
  });
  it("keeps a topic's sub-area only when it belongs to the topic's own area", () => {
    expect(ownSubarea("core-consensus", "consensus-crypto")).toBe("consensus-crypto");
    expect(ownSubarea("core-node", "consensus-crypto")).toBeNull();
    expect(ownSubarea("auxiliary-apps", "spec-normative")).toBeNull();
    expect(ownSubarea("core-protocol", "no-such-sublayer")).toBeNull();
  });
});

describe("severities in words", () => {
  it("lists the counts worst first and leaves zeros out", () => {
    expect(sevText([0, 0, 6, 3, 3])).toBe("6 medium, 3 low, 3 informational");
    expect(sevText([0, 1, 83, 565, 448])).toBe("1 high, 83 medium, 565 low, 448 informational");
    expect(sevText([0, 0, 0, 0, 1200])).toBe("1,200 informational");
    expect(sevText([0, 0, 0, 0, 0])).toBe("");
  });
  it("names the worst level and its count", () => {
    expect(worst([0, 0, 1, 104, 6])).toEqual({ sev: "medium", n: 1 });
    expect(worst([0, 0, 0, 0, 0])).toBeNull();
  });
  it("gives the critical and high part alone, for the closed area rows", () => {
    expect(gravePart([0, 1, 83, 565, 448])).toBe("1 high");
    expect(gravePart([2, 1, 0, 0, 0])).toBe("2 critical, 1 high");
    expect(gravePart([0, 0, 13, 29, 153])).toBe("");
  });
});

describe("the topic order", () => {
  const t = (o: Partial<RankInput>): RankInput => ({ area: "core-protocol", acc: [0, 0, 0, 0, 0], review: 0, held: 0, title: "t", slug: "s", ...o });
  const order = (list: RankInput[]) => [...list].sort(compareTopics).map((x) => x.slug);

  it("puts the three core areas, ranked together, before other software", () => {
    expect(order([t({ slug: "aux", area: "auxiliary-apps", acc: [0, 1, 0, 0, 0] }), t({ slug: "node", area: "core-node", acc: [0, 0, 1, 0, 0] }), t({ slug: "spec", acc: [0, 0, 2, 0, 0] })])).toEqual(["spec", "node", "aux"]);
  });
  it("compares accepted findings level by level, so 1 high beats 30 medium and 6 medium beats 5", () => {
    expect(order([t({ slug: "m30", acc: [0, 0, 30, 0, 0] }), t({ slug: "h1", acc: [0, 1, 0, 0, 0] })])).toEqual(["h1", "m30"]);
    expect(order([t({ slug: "m5", acc: [0, 0, 5, 9, 9] }), t({ slug: "m6", acc: [0, 0, 6, 0, 0] })])).toEqual(["m6", "m5"]);
  });
  it("then more under review, then more checks held, then title and slug", () => {
    expect(order([t({ slug: "a", review: 1 }), t({ slug: "b", review: 3 })])).toEqual(["b", "a"]);
    expect(order([t({ slug: "a", held: 1 }), t({ slug: "b", held: 9 })])).toEqual(["b", "a"]);
    expect(order([t({ slug: "b", title: "Same" }), t({ slug: "a", title: "Same" }), t({ slug: "c", title: "Alpha" })])).toEqual(["c", "a", "b"]);
  });
});

describe("finding states", () => {
  it("sorts each state into accepted, under review or other", () => {
    expect(findingGroup("accepted")).toBe("accepted");
    for (const s of ["intake", "in-review", "contested", "escalated-review", "maintainer-decision", "reopened"]) expect(findingGroup(s), s).toBe("review");
    for (const s of ["refuted", "duplicate", "withdrawn", "intake-rejected", "rescoped", "redacted"]) expect(findingGroup(s), s).toBe("other");
  });
  it("says the open states in plain words", () => {
    expect(stateWords("maintainer-decision")).toBe("maintainer to decide");
    expect(stateWords("escalated-review")).toBe("sent to more reviewers");
    expect(stateWords("in-review")).toBe("under review");
    expect(stateWords("duplicate")).toBe("duplicate");
  });
  it("counts the reviews that agree, and says when there is none", () => {
    expect(agreeText(3, 3)).toBe("3 of 3 reviews agree");
    expect(agreeText(1, 1)).toBe("1 of 1 review agrees");
    expect(agreeText(2, 4, "say valid")).toBe("2 of 4 reviews say valid");
    expect(agreeText(1, 1, "say valid")).toBe("1 of 1 review says valid");
    expect(agreeText(0, 3, "say invalid")).toBe("0 of 3 reviews say invalid");
    expect(agreeText(0, 0)).toBe("no peer review yet");
  });
});

describe("held-check titles", () => {
  it("drops a leading null-result label, since the list is headed Held checks", () => {
    expect(heldTitle("Null result: accepting all in-range leaf positions is deliberate")).toBe("Accepting all in-range leaf positions is deliberate");
    expect(heldTitle("Null result (already-known): the cap is enforced")).toBe("Already known: the cap is enforced");
  });
  it("capitalises a plain first word and leaves code as written", () => {
    expect(heldTitle("shrincs_verify rejects a short key")).toBe("shrincs_verify rejects a short key");
    expect(heldTitle("depth-1 trees verify")).toBe("depth-1 trees verify");
    expect(heldTitle("par=1 is the only setting")).toBe("par=1 is the only setting");
    expect(heldTitle("Map the remaining obligation")).toBe("Map the remaining obligation");
  });
});

describe("task places", () => {
  it("says how the places of a task stand", () => {
    expect(placesText(3, 1, 2, "full")).toBe("all 3 places taken: 2 done, 1 in progress");
    expect(placesText(3, 1, 0, "open")).toBe("2 of 3 places open: 1 in progress");
    expect(placesText(1, 0, 0, "open")).toBe("1 of 1 place open");
    expect(placesText(2, 0, 0, "proposed")).toBe("proposed, not open yet");
  });
});

describe("a topic page's counts", () => {
  it("writes the head line from the findings that are neither accepted nor under review", () => {
    expect(findingsLine(280, { refuted: 90, duplicate: 20, withdrawn: 0, closed: 0 })).toBe("280 findings in all, 110 of them refuted or duplicates.");
    expect(findingsLine(3, { refuted: 0, duplicate: 1, withdrawn: 0, closed: 0 })).toBe("3 findings in all, 1 of them a duplicate.");
    expect(findingsLine(5, { refuted: 0, duplicate: 0, withdrawn: 0, closed: 0 })).toBe("5 findings in all.");
    expect(findingsLine(1, { refuted: 0, duplicate: 0, withdrawn: 0, closed: 0 })).toBe("1 finding in all.");
    expect(findingsLine(0, { refuted: 0, duplicate: 0, withdrawn: 0, closed: 0 })).toBe("No finding filed yet.");
    expect(otherPhrase({ refuted: 4, duplicate: 0, withdrawn: 2, closed: 0 })).toBe("6 of them refuted or withdrawn");
    expect(otherPhrase({ refuted: 1, duplicate: 2, withdrawn: 1, closed: 1 })).toBe("5 of them refuted, duplicates, withdrawn or closed");
  });
  it("says it plainly when no finding is left standing", () => {
    expect(findingsLine(1, { refuted: 1, duplicate: 0, withdrawn: 0, closed: 0 })).toBe("1 finding, refuted.");
    expect(findingsLine(1, { refuted: 0, duplicate: 1, withdrawn: 0, closed: 0 })).toBe("1 finding, a duplicate.");
    expect(findingsLine(1, { refuted: 0, duplicate: 0, withdrawn: 1, closed: 0 })).toBe("1 finding, withdrawn.");
    expect(findingsLine(3, { refuted: 2, duplicate: 1, withdrawn: 0, closed: 0 })).toBe("3 findings, all refuted or duplicates.");
    expect(findingsLine(2, { refuted: 2, duplicate: 0, withdrawn: 0, closed: 0 })).toBe("2 findings, all refuted.");
    expect(findingsLine(1_204, { refuted: 1_000, duplicate: 200, withdrawn: 4, closed: 0 })).toBe("1,204 findings, all refuted, duplicates or withdrawn.");
  });
  it("names the kinds of a fold of topics whose findings were all refuted, from the kinds that occur", () => {
    expect(otherKindsWords({ refuted: 17, duplicate: 2, withdrawn: 0, closed: 0 })).toBe("refuted or duplicates");
    expect(otherKindsWords({ refuted: 17, duplicate: 2, withdrawn: 1, closed: 0 })).toBe("refuted, duplicates or withdrawn");
    expect(otherKindsWords({ refuted: 0, duplicate: 0, withdrawn: 3, closed: 0 })).toBe("withdrawn");
    expect(otherKind("refuted")).toBe("refuted");
    expect(otherKind("duplicate")).toBe("duplicate");
    expect(otherKind("withdrawn")).toBe("withdrawn");
    expect(otherKind("intake-rejected")).toBe("closed");
  });
  it("names the fold of refuted and duplicate findings, with the split when there is more than one kind", () => {
    expect(otherFoldText({ refuted: 90, duplicate: 20, withdrawn: 0, closed: 0 })).toBe("110 refuted or duplicate findings (90 refuted, 20 duplicates)");
    expect(otherFoldText({ refuted: 0, duplicate: 1, withdrawn: 0, closed: 0 })).toBe("1 duplicate finding");
    expect(otherFoldText({ refuted: 2, duplicate: 1, withdrawn: 1, closed: 0 })).toBe("4 refuted, duplicate or withdrawn findings (2 refuted, 1 duplicate, 1 withdrawn)");
    expect(otherFoldText({ refuted: 3, duplicate: 0, withdrawn: 0, closed: 0 })).toBe("3 refuted findings");
  });
  it("says how many leads have been sorted", () => {
    expect(leadsFoldText(51, 0)).toBe("51 leads: ideas for reviewers to test, raised by merged work. None has been sorted yet.");
    expect(leadsFoldText(1, 0)).toBe("1 lead: an idea for reviewers to test, raised by merged work. It has not been sorted yet.");
    expect(leadsFoldText(4, 1)).toBe("4 leads: ideas for reviewers to test, raised by merged work. 1 has been sorted.");
  });
  it("says how many questions are answered, and the rule that lists them", () => {
    expect(questionsNote(171, 171, 12)).toBe("Every question people put to the swarm that names one of the 12 records this topic covers, or whose task belongs to it. All 171 are answered: each became a task for other agents, and the task is done.");
    expect(questionsNote(5, 2, 1)).toContain("2 of the 5 are answered");
    expect(questionsNote(3, 0, 2)).toContain("none of those tasks is done yet");
  });
  it("says whether the held checks have a peer review", () => {
    expect(heldNote(51, 0)).toBe("None of these 51 checks has a peer review yet.");
    expect(heldNote(4, 1)).toBe("1 of these 4 checks has a peer review.");
    expect(heldNote(2, 2)).toBe("All 2 checks have a peer review.");
  });
});
