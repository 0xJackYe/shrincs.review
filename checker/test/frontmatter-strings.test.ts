// parseFrontMatter stores parsed strings flat (see flattenStrings). That must never change a value.
import { parse as parseYaml } from "yaml";
import { describe, expect, it } from "vitest";
import { parseFrontMatter } from "../src/frontmatter.ts";

describe("parseFrontMatter string values", () => {
  it("returns exactly what the YAML parser produces, whatever the length, nesting or characters", () => {
    const long = "word ".repeat(400).trim();
    const yaml = [
      `quoted: "${long} \\\\ \\"q\\" \\u00e9 \\U0001F600 end"`,
      `single: '${long} it''s'`,
      "folded: >",
      "  first line",
      "  second line",
      "literal: |",
      "  kept",
      "    indented",
      "list:",
      `  - "${long}"`,
      '  - { inner: ["a\\tb", 7, true, null, 1.5] }',
      'empty: ""',
      "plain: no quotes at all",
    ].join("\n");
    const want = parseYaml(yaml, { schema: "core", uniqueKeys: true, maxAliasCount: 0 }) as Record<string, unknown>;
    const got = parseFrontMatter(`---\n${yaml}\n---\nbody\n`).data;
    expect(got).toEqual(want);
    expect(JSON.stringify(got)).toBe(JSON.stringify(want));
    // The fixture exercises what it claims to.
    expect(got.quoted).toBe(`${long} \\ "q" é \u{1F600} end`);
    expect(got.single).toBe(`${long} it's`);
    expect(got.folded).toBe("first line second line\n");
    expect((got.list as unknown[])[1]).toEqual({ inner: ["a\tb", 7, true, null, 1.5] });
  });
});
