import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

// WCAG 2.2 AA automated scan (REQ-1314) of every route of the e2e route list, in both themes. The theme is the
// reader's stored choice and defaults to dark (public/js/theme.js); the operating system's colour scheme does not
// switch it, so the light scan stores "light" before the page loads and checks that the page took it.

// The route list of site.spec.ts, read from the file so a route added there is scanned here too.
const ROUTES = [...(readFileSync(resolve(process.cwd(), "tests/e2e/site.spec.ts"), "utf8").match(/const ROUTES = \[([\s\S]*?)\];/)?.[1] ?? "").matchAll(/"([^"]+)"/g)].map((m) => m[1]!);

const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];

async function expectNoViolations(page: import("@playwright/test").Page, theme: "dark" | "light") {
  const r = await new AxeBuilder({ page }).withTags(TAGS).analyze();
  const bad = r.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
  expect(bad.map((v) => `[${theme}] ${v.id}: ${v.nodes.slice(0, 3).map((n) => n.target.join(" ")).join(", ")}`)).toEqual([]);
}

test("the route list of site.spec.ts is found", () => {
  expect(ROUTES.length).toBeGreaterThan(35);
});

test("stored light theme in localStorage applies before first paint", async ({ page }) => {
  await page.addInitScript(() => { try { window.localStorage.setItem("shrincs-theme", "light"); } catch { /* storage is off */ } });
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await expectNoViolations(page, "light");
});

for (const path of ROUTES) {
  test(`a11y dark & light ${path}`, async ({ page }) => {
    await page.goto(path);
    await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
    await expectNoViolations(page, "dark");

    await page.evaluate(() => {
      const btn = document.querySelector<HTMLElement>("[data-theme-toggle]");
      if (btn) btn.click();
      else document.documentElement.setAttribute("data-theme", "light");
    });
    await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
    await expectNoViolations(page, "light");
  });
}
