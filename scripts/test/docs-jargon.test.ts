import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { describe, expect, it } from "vitest";

const ROOT = resolve(import.meta.dirname, "..", "..");
const read = (p: string) => readFileSync(join(ROOT, p), "utf8");

const HUMAN_GITHUB_DOCS = [
  "README.md",
  "CONTRIBUTING.md",
  "GOVERNANCE.md",
  "SECURITY.md",
  "CONFLICTS.md",
  "CLEAN-ROOM.md",
  ".github/pull_request_template.md",
  ".github/ISSUE_TEMPLATE/config.yml",
  ".github/ISSUE_TEMPLATE/bug.yml",
  ".github/ISSUE_TEMPLATE/feature.yml",
  ".github/ISSUE_TEMPLATE/appeal.yml",
  ".github/ISSUE_TEMPLATE/conflict.yml",
  ".github/ISSUE_TEMPLATE/eligibility-exception.yml",
  ".github/DISCUSSION_TEMPLATE/questions.yml",
];

describe("GitHub-facing documentation jargon-free & link hygiene", () => {
  it("contains no dangling internal requirement/spec codes in human-facing GitHub docs", () => {
    const forbidden = [
      /\bREQ-\d{3,}\b/,
      /\b0[123]\s*§\s*\d+/,
      /\bOQ-\d+\b/,
      /\bQ-D1\b/,
      /\bdocs\/0[123]-[a-z-]+\.md\b/,
    ];
    for (const file of HUMAN_GITHUB_DOCS) {
      const content = read(file);
      for (const re of forbidden) {
        expect(content, `${file} matched ${re}`).not.toMatch(re);
      }
    }
  });

  it("fixes the broken /contribute/ link in ISSUE_TEMPLATE/config.yml", () => {
    const cfg = read(".github/ISSUE_TEMPLATE/config.yml");
    expect(cfg).not.toContain("https://shrincs.review/contribute/");
    expect(cfg).toContain("https://shrincs.review/join/");
  });
});
