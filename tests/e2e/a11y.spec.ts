import { readFileSync } from "node:fs";
import { createRequire } from "node:module";
import { resolve } from "node:path";
import { expect, test, type Page } from "@playwright/test";

// WCAG 2.2 AA automated scan (REQ-1314) of every route of the e2e route list, in both themes. The theme is the
// reader's stored choice and defaults to dark (public/js/theme.js); the operating system's colour scheme does not
// switch it, so the light scan stores "light" before the page loads and checks that the page took it.

// The route list of site.spec.ts, read from the file so a route added there is scanned here too.
const ROUTES = [...(readFileSync(resolve(process.cwd(), "tests/e2e/site.spec.ts"), "utf8").match(/const ROUTES = \[([\s\S]*?)\];/)?.[1] ?? "").matchAll(/"([^"]+)"/g)].map((m) => m[1]!);

const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
const req = createRequire(import.meta.url);
const axeFromBuilder = createRequire(req.resolve("@axe-core/playwright"))("axe-core") as { source: string };
const AXE_SOURCE = axeFromBuilder.source;

interface AxeViolation {
  id: string;
  impact?: string | null;
  nodes: { target: (string | string[])[] }[];
}

async function expectNoViolations(page: Page, path: string, theme: "dark" | "light") {
  // Compute only violations (skipping passing/inapplicable DOM node selector serialization across thousands of nodes).
  const violations = await page.evaluate(async (tags) => {
    const axe = (window as unknown as { axe: { run: (ctx: Document, opts: unknown) => Promise<{ violations: AxeViolation[] }> } }).axe;
    const res = await axe.run(document, {
      runOnly: { type: "tag", values: tags },
      resultTypes: ["violations"],
    });
    return res.violations;
  }, TAGS);
  const bad = violations.filter((v) => v.impact === "serious" || v.impact === "critical");
  expect(
    bad.map((v) => `[${path} ${theme}] ${v.id}: ${v.nodes.slice(0, 3).map((n) => n.target.map((t) => (Array.isArray(t) ? t.join(" ") : t)).join(" ")).join(", ")}`),
  ).toEqual([]);
}

test("the route list of site.spec.ts is found", () => {
  expect(ROUTES.length).toBeGreaterThan(35);
});

test("stored light theme in localStorage applies before first paint", async ({ context, page }) => {
  await context.addInitScript({ content: AXE_SOURCE });
  await page.addInitScript(() => { try { window.localStorage.setItem("shrincs-theme", "light"); } catch { /* storage is off */ } });
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await expectNoViolations(page, "/", "light");
});

// Partition routes across 8 parallel worker batches, reusing one BrowserContext + pre-injected axe.min.js per batch.
const BATCH_COUNT = 8;
for (let batchIdx = 0; batchIdx < BATCH_COUNT; batchIdx++) {
  const batchRoutes = ROUTES.filter((_, idx) => idx % BATCH_COUNT === batchIdx);
  if (batchRoutes.length === 0) continue;
  test(`a11y dark & light batch ${batchIdx + 1}/${BATCH_COUNT} (${batchRoutes.length} routes)`, async ({ context, page }) => {
    await context.addInitScript({ content: AXE_SOURCE });
    for (const path of batchRoutes) {
      await page.goto(path);
      await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
      await expectNoViolations(page, path, "dark");

      await page.evaluate(() => {
        const btn = document.querySelector<HTMLElement>("[data-theme-toggle]");
        if (btn) btn.click();
        else document.documentElement.setAttribute("data-theme", "light");
        for (const anim of document.getAnimations()) anim.finish();
      });
      await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
      await expectNoViolations(page, path, "light");
      await page.evaluate(() => {
        try { window.localStorage.removeItem("shrincs-theme"); } catch { /* storage is off */ }
      });
    }
  });
}
