import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { expect, test } from "@playwright/test";

// Hard rule 1 of the redesign, checked on every page instead of section by section: nothing this site authors names
// the kind of computer that hash-based signatures are meant to outlast. Not in text, headings, alt text, figure
// text, titles, meta descriptions or attributes; neither does the abbreviation of the "post-..." term. The site says
// "post elliptic curve cryptography" instead.
//
// What this test does not judge is text the site only carries: the titles and bodies of records (tasks, findings,
// questions, leads, notices), the protocol text, and identifiers of pinned sources. Record text is marked in the
// markup and removed before the check; the two known identifiers are listed below by their exact spelling.

// The word is built here so that a search of the repository for it finds only real occurrences.
const WORD = ["quan", "tum"].join("");
const ABBREVIATION = ["P", "Q", "C"].join("");
const BANNED = new RegExp(`${WORD}|\\b${ABBREVIATION}\\b`, "i");

// Identifiers of pinned sources that contain the abbreviation. They are names this site does not author (a GitHub
// repository and a baseline pin key), printed exactly as the baseline records them. Nothing else is exempt.
const PINNED_IDENTIFIERS = [
  `${ABBREVIATION.toLowerCase()}-workgroup/CHECKSIGMUX`, // the repository of the pinned integration draft (baseline pin "csm")
  `impl-applied${ABBREVIATION.toLowerCase()}`, // a baseline pin key, in the licence table of /about/ and /about/licenses/
];

// Record text, as the pages mark it: contributor Markdown, untrusted envelopes, verbatim values, record titles in
// lists and tables, the page title of a record page, and the protocol text shown on /join/.
const RECORD_TEXT = ".prose-ugc, [data-untrusted], .verbatim, .row-title, .col-title, [data-protocol-text], title, meta[property='og:title'], meta[name='twitter:title']";

// The route list of site.spec.ts, read from the file so a route added there is covered here too.
const ROUTES = [...(readFileSync(resolve(process.cwd(), "tests/e2e/site.spec.ts"), "utf8").match(/const ROUTES = \[([\s\S]*?)\];/)?.[1] ?? "").matchAll(/"([^"]+)"/g)].map((m) => m[1]!);
const PAGES = [...ROUTES, "/no-such-page/"];
// Plain-text and feed outputs the site writes itself (the protocol copies are verbatim and are not listed).
const TEXT_OUTPUTS = ["/llms.txt", "/llms-full.txt", "/results.txt", "/activity.xml"];

/** The first banned match with some text around it, or null. Pinned identifiers are taken out first. */
function firstMatch(text: string): string | null {
  let own = text;
  for (const id of PINNED_IDENTIFIERS) own = own.split(id).join("");
  const m = BANNED.exec(own);
  return m ? own.slice(Math.max(0, m.index - 60), m.index + 60).replace(/\s+/g, " ") : null;
}

test("the route list of site.spec.ts is found", () => {
  expect(ROUTES.length).toBeGreaterThan(35);
});

test("the check itself works: it finds the word and the abbreviation, and passes the pinned identifiers", () => {
  expect(firstMatch(`a ${WORD} computer`)).not.toBeNull();
  expect(firstMatch(`Post-${WORD.toUpperCase()} signatures`)).not.toBeNull();
  expect(firstMatch(`leaf version 0xc2 (${ABBREVIATION})`)).not.toBeNull();
  expect(firstMatch(`a ${ABBREVIATION.toLowerCase()} leaf`)).not.toBeNull();
  expect(firstMatch("post elliptic curve cryptography")).toBeNull();
  for (const id of PINNED_IDENTIFIERS) expect(firstMatch(`pin ${id} at a commit`)).toBeNull();
});

test("the site's own HTML pages do not use the banned word", async ({ page }) => {
  await page.goto("/");
  const results = await page.evaluate(
    async ({ routes, recordText }) => {
      const parser = new DOMParser();
      return Promise.all(
        routes.map(async (route) => {
          const res = await fetch(route);
          const html = await res.text();
          const doc = parser.parseFromString(html, "text/html");
          doc.querySelectorAll(recordText).forEach((e) => e.remove());
          return { route, status: res.status, own: doc.documentElement.outerHTML };
        }),
      );
    },
    { routes: PAGES, recordText: RECORD_TEXT },
  );
  for (const { route, status, own } of results) {
    expect(status, route).toBe(route === "/no-such-page/" ? 404 : 200);
    expect(own.length, route).toBeGreaterThan(500);
    expect(firstMatch(own), route).toBeNull();
  }
});

test("the site's own plain-text and feed outputs do not use the banned word", async ({ request }) => {
  for (const file of TEXT_OUTPUTS) {
    const res = await request.get(file);
    expect(res.status(), file).toBe(200);
    const text = await res.text();
    expect(text.length, file).toBeGreaterThan(200);
    expect(firstMatch(text), file).toBeNull();
  }
});
