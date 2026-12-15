import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { expect, test } from "@playwright/test";

// Nothing scrolls sideways on a phone (UX audit item 2, KICKOFF19 section 1): every route of the e2e route list,
// at 390x844 and on the narrowest phones still in use, 320x568. Wide tables and code blocks scroll inside their own
// box instead.

// The route list of site.spec.ts, read from the file so a route added there is covered here too.
const ROUTES = [...(readFileSync(resolve(process.cwd(), "tests/e2e/site.spec.ts"), "utf8").match(/const ROUTES = \[([\s\S]*?)\];/)?.[1] ?? "").matchAll(/"([^"]+)"/g)].map((m) => m[1]!);

test("the route list of site.spec.ts is found", () => {
  expect(ROUTES.length).toBeGreaterThan(35);
});

// Check both phone viewports per navigation across 8 parallel worker batches to avoid 120 redundant context launches.
const BATCH_COUNT = 8;
for (let batchIdx = 0; batchIdx < BATCH_COUNT; batchIdx++) {
  const batchRoutes = ROUTES.filter((_, idx) => idx % BATCH_COUNT === batchIdx);
  if (batchRoutes.length === 0) continue;
  test(`no sideways scroll at 390x844 and 320x568: batch ${batchIdx + 1}/${BATCH_COUNT}`, async ({ page }) => {
    for (const route of batchRoutes) {
      await page.setViewportSize({ width: 390, height: 844 });
      await page.goto(route);
      for (const [width, height] of [[390, 844], [320, 568]] as const) {
        if (width !== 390) await page.setViewportSize({ width, height });
        const m = await page.evaluate(() => {
          const win = window.innerWidth;
          const doc = document.documentElement.scrollWidth;
          // Name what sticks out, to make a failure readable: the deepest elements past the right edge that are not
          // inside a box that scrolls on its own.
          const scrolls = (el: Element | null): boolean => !!el && el !== document.body && (/(auto|scroll)/.test(getComputedStyle(el).overflowX) || scrolls(el.parentElement));
          const out = doc <= win ? [] : [...document.querySelectorAll("body *")]
            .filter((e) => e.getBoundingClientRect().right > win + 1 && !scrolls(e.parentElement) && ![...e.children].some((c) => c.getBoundingClientRect().right > win + 1))
            .slice(0, 4).map((e) => `${e.tagName.toLowerCase()}${e.className && typeof e.className === "string" ? `.${e.className.split(" ")[0]}` : ""} right=${Math.round(e.getBoundingClientRect().right)}`);
          return { win, doc, out };
        });
        expect(m.win, `${route} @ ${width}`).toBe(width);
        expect(m.doc, `${route} @ ${width}: document is ${m.doc}px wide; sticking out: ${m.out.join(", ")}`).toBeLessThanOrEqual(m.win);
      }
    }
  });
}
