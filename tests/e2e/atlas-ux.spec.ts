import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const ATLAS_ROUTES = [
  "/atlas/",
  "/atlas/graph/",
  "/atlas/core-protocol/",
  "/atlas/core-consensus/",
  "/atlas/core-node/",
  "/atlas/auxiliary-apps/",
];

test("atlas pages remain pure text-first lookup with Core vs. Auxiliary isolation, zero inline styles, and direct Go-to-Graph navigation", async ({ page }) => {
  await page.goto("/atlas/");
  await expect(page.locator("h1")).toHaveCount(1);

  // Pure text lookup: no heavy graph canvas or SVG workbench embedded on /atlas/
  await expect(page.locator("canvas[data-constellation-canvas]")).toHaveCount(0);
  await expect(page.locator("svg[data-graph-svg]")).toHaveCount(0);
  await expect(page.locator("#topics")).toBeVisible();

  // The three core areas (specification, consensus code, node) side by side; other software in its own fold
  const coreAreas = page.locator("[data-areas='cards']");
  await expect(coreAreas).toBeVisible();
  await expect(coreAreas.locator("[data-area-card='core-protocol']")).toHaveCount(1);
  await expect(coreAreas.locator("[data-area-card='core-consensus']")).toHaveCount(1);
  await expect(coreAreas.locator("[data-area-card='core-node']")).toHaveCount(1);
  await expect(page.locator("details#other[data-area-fold='auxiliary-apps']")).toBeVisible();

  // Strict CSP style-src 'self' check: zero inline style attributes anywhere in document
  const html = await page.content();
  expect(html).not.toMatch(/\sstyle="/);

  // Top of /atlas/ has no graph callout banner; Atlas and Graph live directly in the top site navigation bar
  await expect(page.locator(".page-head .atlas-graph-cta")).toHaveCount(0);
  const navAtlas = page.locator("header nav[aria-label='Main'] a[data-nav='atlas']");
  const navGraph = page.locator("header nav[aria-label='Main'] a[data-nav='graph']");
  await expect(navAtlas).toBeVisible();
  await expect(navAtlas).toHaveAttribute("href", "/atlas/");
  await expect(navAtlas).toHaveAttribute("aria-current", "page");
  await expect(navGraph).toBeVisible();
  await expect(navGraph).toHaveAttribute("href", "/atlas/graph/");
  await navGraph.click();
  await expect(page).toHaveURL(/\/atlas\/graph\/$/);
  await expect(page.locator("h1")).toHaveText(/^Every ticket is a dot\./);
  await expect(page.locator("header nav[aria-label='Main'] a[data-nav='graph']")).toHaveAttribute("aria-current", "page");

  // And the graph page leads back to the Knowledge Atlas from the header nav
  const backToAtlas = page.locator("header nav[aria-label='Main'] a[data-nav='atlas']");
  await expect(backToAtlas).toBeVisible();
  await expect(backToAtlas).toHaveAttribute("href", "/atlas/");
  await backToAtlas.click();
  await expect(page).toHaveURL(/\/atlas\/$/);
});

// The Graph page's own checks (still picture with scripts off, drawer, card, deep links, phone) are in graph.spec.ts.

test("all atlas text pages, topic pages, and full-screen graph page pass WCAG AA and have zero 320px overflow", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "axe checks require JS");

  for (const route of ATLAS_ROUTES) {
    await page.setViewportSize({ width: 320, height: 640 });
    const res = await page.goto(route);
    expect(res?.status(), `status on ${route}`).toBe(200);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow, `320px overflow on ${route}`).toBeLessThanOrEqual(0);

    const axe = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
    const bad = axe.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
    expect(bad.map((v) => `${v.id}: ${v.help}`), `a11y on ${route}`).toEqual([]);
  }

  // Verify topic page is pure text lookup with its jump links and zero 320px overflow / WCAG violations
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/atlas/");
  const topicHref = await page.locator("#topic-rows tr a[href^='/atlas/topic/']").first().getAttribute("href");
  expect(topicHref).toBeTruthy();
  await page.goto(topicHref!);
  await expect(page.locator("svg[data-graph-svg]")).toHaveCount(0);
  await expect(page.locator("nav.atlas-jump-bar")).toBeVisible();

  await page.setViewportSize({ width: 320, height: 640 });
  const topicOverflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(topicOverflow).toBeLessThanOrEqual(0);
  const topicAxe = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
  const topicBad = topicAxe.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
  expect(topicBad.map((v) => v.id)).toEqual([]);
});
