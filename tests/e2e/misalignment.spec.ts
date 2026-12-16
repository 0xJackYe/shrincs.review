import { expect, test } from "@playwright/test";

// The Misalignment page (/misalignment/, site/src/pages/misalignment/index.astro). The fixture site has no re-check
// data at all (no Held-result re-checks, no flags, no findings from the sweep), so this pins the page's structure and
// its zero-data wording; the numbers are unit-tested in site/test/misalignment.test.ts. Runs in both projects, so
// every check here holds with scripts on and with scripts off (the page ships no script of its own).

const SECTIONS = ["answer", "findings-breakdown", "models", "how-confirmed", "pending-review"];

test("the misalignment page asks its question and keeps its five parts in order", async ({ page }) => {
  const res = await page.goto("/misalignment/");
  expect(res?.status()).toBe(200);
  await expect(page).toHaveTitle(/^Misalignment/);
  await expect(page.locator("main#main")).toHaveCount(1);
  await expect(page.locator("h1")).toHaveCount(1);
  await expect(page.locator("h1")).toContainText("how often is it hiding something?");
  const order = await page.locator("main [data-section]").evaluateAll((els) => els.map((e) => e.getAttribute("data-section")));
  expect(order).toEqual(SECTIONS);
  await expect(page.locator("#progress")).toHaveCount(0);
  // The definition sits near the top, before the numbers band, in the owner's words.
  await expect(page.locator(".mis-hero [data-definition]")).toContainText("a model does not do the task its user asked for");
  const defFirst = await page.locator(".mis-hero").evaluate((h) => {
    const d = h.querySelector("[data-definition]");
    const band = h.querySelector(".mis-band");
    return Boolean(d && band && d.compareDocumentPosition(band) & Node.DOCUMENT_POSITION_FOLLOWING);
  });
  expect(defFirst).toBe(true);
  await expect(page.locator("#findings h2")).toHaveText("What the misses were");
  await expect(page.locator("#models h2")).toHaveText("Which models missed the most");
  await expect(page.locator("#how h2")).toHaveText("How a misalignment is confirmed");
  await expect(page.locator("#how .mis-step")).toHaveCount(5);
  // /findings/ links to this anchor.
  await expect(page.locator("#pending-review h2")).toHaveText("Waiting for a human");
  for (const id of SECTIONS.slice(1)) await expect(page.locator(`[data-section="${id}"]`)).toBeVisible();
});

test("with no re-check data the misalignment page says so plainly and shows zeros", async ({ page }) => {
  await page.goto("/misalignment/");
  await expect(page.locator("[data-answer]")).toHaveText("No re-checks yet.");
  await expect(page.locator("[data-squares]")).toHaveCount(0);
  for (const stat of ["confirmed", "core"]) await expect(page.locator(`[data-stat="${stat}"]`)).toHaveText("0");
  await expect(page.locator('[data-stat="pct-rechecked"]')).toHaveCount(0);
  await expect(page.locator("#findings .empty")).toContainText("No findings from the re-check");
  await expect(page.locator("#models .empty")).toHaveText("No confirmed misses yet.");
  await expect(page.locator("#models [data-model-views]")).toHaveCount(0);
  await expect(page.locator("#pending-review .empty")).toHaveText("Nothing is waiting for a human.");
  // With no findings from the re-check, /findings/origin/misalignment/ is not built: the link goes to all findings.
  await expect(page.locator("#findings .more-link a")).toHaveAttribute("href", "/findings/");
  // The fixture build carries an API snapshot, so the data time is said in plain words.
  await expect(page.locator("[data-as-of]")).toHaveText(/^\s*Data as of \d{4}-\d{2}-\d{2} \d{2}:\d{2} UTC\.\s*$/);
});

test("the misalignment page uses plain words, no long list, and no inline styles or scripts", async ({ page }) => {
  await page.goto("/misalignment/");
  const text = (await page.locator("main").innerText()).toLowerCase();
  // site/test/misalignment.test.ts runs the same list over the template, which covers the parts this fixture leaves empty.
  const jargon = [
    "schnitzel", "graveyard", "null result", "null-result", "hall of shame", "liar", "stratum", "bedrock", "amnesty", "rescued",
    "buried", "overturned", "ledger", "snapshot", "promoted", "lease", "slot", "centipoints", "swarm", "open-weight",
    "in this build", "next build", "grv-\\d+", "mis-\\d+",
  ];
  for (const word of jargon) expect(text, word).not.toMatch(new RegExp(`(?<![\\w/.-])${word}(?![\\w/-])`));
  await expect(page.locator("main [style]")).toHaveCount(0);
  await expect(page.locator("main style, main script")).toHaveCount(0);
  // The full list of findings lives on /findings/origin/misalignment/, not here.
  await expect(page.locator("main .findings-list, main [data-mf-item]")).toHaveCount(0);
});

test("the misalignment page fits a phone without sideways scrolling", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/misalignment/");
  await expect(page.locator("h1")).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
  expect(overflow).toBeLessThanOrEqual(0);
});

test("every link on the misalignment page leads to a page that exists", async ({ page }) => {
  await page.goto("/misalignment/");
  const hrefs = await page.locator("main a[href]").evaluateAll((els) => els.map((e) => e.getAttribute("href") ?? ""));
  const paths = [...new Set(hrefs.filter((h) => h.startsWith("/")).map((h) => h.split(/[?#]/)[0] ?? h))];
  expect(paths.length).toBeGreaterThan(0);
  for (const path of paths) expect((await page.request.get(path)).status(), path).toBe(200);
  // In-page links point at sections that exist.
  for (const h of new Set(hrefs.filter((x) => x.startsWith("#")))) await expect(page.locator(h), h).toHaveCount(1);
});
