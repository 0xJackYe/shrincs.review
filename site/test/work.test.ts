// Helpers of the Findings section pages (site/src/lib/work.ts): newest rows, facet counts, labels, wrapped
// identifiers and the heading levels of contributor Markdown.
import { describe, expect, it } from "vitest";
import { SECTION_LIMIT, dateOnly, facetCounts, fieldLabel, fitHeadings, idParts, isOpenQuestion, isQuestion, isTimestamp, newest } from "../src/lib/work.ts";

describe("newest", () => {
  const rows = [
    { id: "GRV-000001", at: "2026-12-01" },
    { id: "GRV-000003", at: "2026-12-11T04:10:00Z" },
    { id: "GRV-000002", at: "2026-12-11" },
    { id: "GRV-auto-FND-000002", at: "2026-12-01" },
    { id: "GRV-000009", at: "" },
  ];
  it("sorts by date, newest first, then by id, highest first; undated rows go last", () => {
    expect(newest(rows, (r) => r.at, (r) => r.id).map((r) => r.id)).toEqual(["GRV-000003", "GRV-000002", "GRV-auto-FND-000002", "GRV-000001", "GRV-000009"]);
  });
  it("keeps at most the limit, ten by default, and does not change its input", () => {
    const many = Array.from({ length: 25 }, (_, i) => ({ id: `FND-${String(i).padStart(6, "0")}`, at: "2026-12-01" }));
    expect(SECTION_LIMIT).toBe(10);
    expect(newest(many, (r) => r.at, (r) => r.id)).toHaveLength(10);
    expect(newest(many, (r) => r.at, (r) => r.id)[0]!.id).toBe("FND-000024");
    expect(newest(many, (r) => r.at, (r) => r.id, 3)).toHaveLength(3);
    expect(newest(many, (r) => r.at, (r) => r.id, 0)).toEqual([]);
    expect(many[0]!.id).toBe("FND-000000");
  });
});

describe("dateOnly", () => {
  it("cuts a timestamp to its date and leaves a date alone", () => {
    expect(dateOnly("2026-12-10T11:00:00.123Z")).toBe("2026-12-10");
    expect(dateOnly("2026-12-10")).toBe("2026-12-10");
  });
  it("returns anything else unchanged", () => {
    expect(dateOnly("unknown")).toBe("unknown");
    expect(dateOnly("")).toBe("");
  });
});

describe("facetCounts", () => {
  const rows = [{ state: "accepted" }, { state: "refuted" }, { state: "accepted" }];
  const match = (r: { state: string }, v: string) => r.state === v;
  it("counts per value in the facet's own order and drops values no row carries", () => {
    expect(facetCounts(["intake", "accepted", "refuted", "withdrawn"], rows, match)).toEqual([{ value: "accepted", n: 2 }, { value: "refuted", n: 1 }]);
  });
  it("keeps the named value even at zero, so the facet page a reader is on stays in the list", () => {
    expect(facetCounts(["intake", "accepted"], rows, match, "intake")).toEqual([{ value: "intake", n: 0 }, { value: "accepted", n: 2 }]);
  });
  it("is empty when there are no rows", () => {
    expect(facetCounts(["intake", "accepted"], [], match)).toEqual([]);
  });
});

describe("fieldLabel", () => {
  it("turns a front-matter key into a sentence-case label", () => {
    expect(fieldLabel("source_questions")).toBe("Source questions");
    expect(fieldLabel("baseline-pin")).toBe("Baseline pin");
    expect(fieldLabel("state")).toBe("State");
    expect(fieldLabel("created_by_pr")).toBe("Created by PR");
    expect(fieldLabel("discussion_url")).toBe("Discussion URL");
    expect(fieldLabel("id")).toBe("ID");
    expect(fieldLabel("bip_window")).toBe("BIP window");
    expect(fieldLabel("priority")).toBe("Priority");
    expect(fieldLabel("")).toBe("");
  });
});

describe("idParts", () => {
  it("lets a generated identifier break once, after its -auto- prefix", () => {
    expect(idParts("LEAD-auto-FND-000001-1")).toEqual(["LEAD-auto-", "FND-000001-1"]);
    expect(idParts("GRV-auto-FND-000003")).toEqual(["GRV-auto-", "FND-000003"]);
  });
  it("keeps every other identifier whole", () => {
    expect(idParts("FND-000001")).toEqual(["FND-000001"]);
    expect(idParts("SPC-state-management")).toEqual(["SPC-state-management"]);
    expect(idParts("LEAD-000001")).toEqual(["LEAD-000001"]);
  });
  it("loses no character", () => {
    for (const id of ["LEAD-auto-COV-LSE-000123-2", "QST-000002", "GRV-auto-TASK-000004"]) expect(idParts(id).join("")).toBe(id);
  });
});

describe("questions", () => {
  it("knows a captured question by type or by id prefix", () => {
    expect(isQuestion({ id: "QST-000001", type: "question" })).toBe(true);
    expect(isQuestion({ id: "QST-000002", type: "concept" })).toBe(true);
    expect(isQuestion({ id: "CON-merkle-tree", type: "concept" })).toBe(false);
  });
  it("counts a question as open until it is answered or captured in the graph", () => {
    expect(isOpenQuestion({ answer_state: "unanswered" })).toBe(true);
    expect(isOpenQuestion({})).toBe(true);
    expect(isOpenQuestion({ answer_state: "answered" })).toBe(false);
    expect(isOpenQuestion({ answer_state: "captured-in-graph" })).toBe(false);
  });
});

describe("fitHeadings", () => {
  it("moves headings down so the highest lands on the given level", () => {
    expect(fitHeadings("# A\n\ntext\n\n## B\n\n### C", 3)).toBe("### A\n\ntext\n\n#### B\n\n##### C");
    expect(fitHeadings("## Reproduction\n\n1. Sign twice.", 3)).toBe("### Reproduction\n\n1. Sign twice.");
  });
  it("never goes past h6", () => {
    expect(fitHeadings("# A\n\n#### B\n\n##### C", 5)).toBe("##### A\n\n###### B\n\n###### C");
  });
  it("leaves headings that are already low enough, and text without headings", () => {
    expect(fitHeadings("#### A\n\n##### B", 3)).toBe("#### A\n\n##### B");
    expect(fitHeadings("plain text\n#hashtag and C# are not headings", 3)).toBe("plain text\n#hashtag and C# are not headings");
  });
  it("drops a first heading that only repeats the page title", () => {
    expect(fitHeadings("\n# Review `SHRINCS.md` section: Motivation\n\nBody.\n\n## Scope", 3, "Review SHRINCS.md section: Motivation")).toBe("\n\nBody.\n\n### Scope");
    expect(fitHeadings("# Another heading\n\nBody.", 3, "The title")).toBe("### Another heading\n\nBody.");
  });
  it("preserves shorter fences and code comments in a longer example", () => {
    const example = "````md\n```sh\n# a comment\n```\n````";
    expect(fitHeadings(`${example}\n\n## Next`, 3)).toBe(`${example}\n\n### Next`);
  });
  it("requires a closing fence of the same kind with only trailing whitespace", () => {
    const example = "  ~~~text\r\n~~~more\r\n# literal\r\n```\r\n# literal\r\n ~~~~ \t";
    expect(fitHeadings(`${example}\r\n# Next`, 3)).toBe(`${example}\r\n### Next`);
  });
  it("ignores a backtick opener whose info string contains a backtick", () => {
    expect(fitHeadings("```a`b\n\n# Title", 3)).toBe("```a`b\n\n### Title");
  });
  it("keeps a shorter closing run inside an unfinished fence", () => {
    const example = "~~~~\n~~~\n# literal";
    expect(fitHeadings(example, 3)).toBe(example);
  });
  it("does not touch fenced code", () => {
    const md = "# A\n\n```sh\n# a comment\n## still a comment\n```\n\n~~~\n# also code\n~~~\n\n## B";
    expect(fitHeadings(md, 3)).toBe("### A\n\n```sh\n# a comment\n## still a comment\n```\n\n~~~\n# also code\n~~~\n\n#### B");
  });
});

describe("isTimestamp", () => {
  it("accepts a date and an ISO timestamp", () => {
    for (const v of ["2026-12-01", "2026-12-11T04:10:00Z", "2026-12-11T04:57:27.981Z", "2026-12-11T04:10:00+01:00"]) expect(isTimestamp(v), v).toBe(true);
  });
  it("rejects everything else", () => {
    for (const v of ["R0", "2026", "2874-2900", "26-41", "", 20261201, null, undefined, ["2026-12-01"]]) expect(isTimestamp(v), String(v)).toBe(false);
  });
});
