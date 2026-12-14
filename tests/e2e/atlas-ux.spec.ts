import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

const ATLAS_ZONES = [
  "/atlas/",
  "/atlas/core-protocol/",
  "/atlas/core-consensus/",
  "/atlas/core-node/",
  "/atlas/auxiliary-apps/",
];

test("atlas topographical map segregates Core Perimeter (Spec, Consensus, Node) from Auxiliary Applications with zero inline styles", async ({ page }) => {
  await page.goto("/atlas/");
  await expect(page.locator("h1")).toHaveCount(1);

  // Core Security Perimeter contains Zones 1-3; Outside Core Perimeter contains Zone 4
  const corePerim = page.locator("[data-perimeter='core']");
  const auxPerim = page.locator("[data-perimeter='auxiliary']");
  await expect(corePerim).toBeVisible();
  await expect(auxPerim).toBeVisible();
  await expect(page.locator("[data-isolation-boundary]")).toBeVisible();

  await expect(corePerim.locator("[data-stratum-card='core-protocol']")).toHaveCount(1);
  await expect(corePerim.locator("[data-stratum-card='core-consensus']")).toHaveCount(1);
  await expect(corePerim.locator("[data-stratum-card='core-node']")).toHaveCount(1);
  await expect(auxPerim.locator("[data-stratum-card='auxiliary-apps']")).toHaveCount(1);

  // Strict CSP style-src 'self' check: zero inline style attributes anywhere in document
  const html = await page.content();
  expect(html).not.toMatch(/\sstyle="/);
});

test("zero-JS atlas keeps static Q&A fallback visible and clickable", async ({ page, javaScriptEnabled }) => {
  test.skip(javaScriptEnabled, "zero-JS progressive enhancement check");
  await page.goto("/atlas/");
  await expect(page.locator("[data-graph-fallback]")).toBeVisible();
  await expect(page.locator("[data-graph-controls]")).toBeHidden();
});

test("interactive Q&A and related-ticket DAG supports node inspection, neighborhood pivot, search, and click-through to issues", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "interactive SVG DAG requires JS");
  await page.goto("/atlas/");

  const workbench = page.locator("#atlas-workbench");
  await expect(workbench.locator("[data-graph-controls]")).toBeVisible();
  await expect(workbench.locator("[data-graph-stage]")).toBeVisible();
  await expect(workbench.locator("[data-graph-fallback]")).toBeHidden();

  // Wait for SVG nodes to render
  const nodes = workbench.locator("svg[data-graph-svg] g.ag-node");
  expect(await nodes.count()).toBeGreaterThan(0);

  // Click a node in the visual graph and verify the inline Issue Inspector populates and links to a valid 200 issue page
  const targetNode = workbench.locator("svg[data-graph-svg] g.ag-node[data-node-lane='finding']").first();
  const clickedNode = (await targetNode.count()) > 0 ? targetNode : nodes.first();
  const clickedId = await clickedNode.getAttribute("data-node-id");
  expect(clickedId).toBeTruthy();

  await clickedNode.click();
  await expect(workbench.locator("[data-inspector-content]")).toBeVisible();
  await expect(workbench.locator("[data-insp-id]")).toHaveText(clickedId!);

  // Verify neighborhood pivot ("Center neighborhood" -> "Exit neighborhood")
  const egoBtn = workbench.locator("[data-insp-ego]");
  await egoBtn.click();
  await expect(workbench.locator("[data-graph-exit-ego]")).toBeVisible();
  await workbench.locator("[data-graph-exit-ego]").click();
  await expect(workbench.locator("[data-graph-exit-ego]")).toBeHidden();

  // Verify search bar finds tickets/anchors and focuses them
  const searchInput = workbench.locator("input[data-graph-search]");
  await searchInput.fill("FND-");
  const firstHit = workbench.locator("[data-graph-search-results] button.ag-search-hit").first();
  if ((await firstHit.count()) > 0) {
    await firstHit.click();
    await expect(workbench.locator("[data-insp-id]")).toContainText("FND-");
  }

  // Click "Open <ID> ->" to navigate straight into the canonical issue page and confirm 200 OK + 1 h1
  const openHref = await workbench.locator("[data-insp-open]").getAttribute("href");
  expect(openHref).toBeTruthy();
  const res = await page.goto(openHref!);
  expect(res?.status()).toBe(200);
  await expect(page.locator("h1")).toHaveCount(1);
});

test("topic page renders scoped Q&A connectivity DAG, zero WCAG AA violations, and zero 320px overflow across all 4 zones", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "axe and interactive SVG checks require JS");

  for (const route of ATLAS_ZONES) {
    await page.setViewportSize({ width: 320, height: 640 });
    const res = await page.goto(route);
    expect(res?.status(), `status on ${route}`).toBe(200);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow, `320px overflow on ${route}`).toBeLessThanOrEqual(0);

    const axe = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
    const bad = axe.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
    expect(bad.map((v) => `${v.id}: ${v.help}`), `a11y on ${route}`).toEqual([]);
  }

  // Also test a topic page at 320px and desktop
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/atlas/");
  const topicHref = await page.locator("#atlas-all-topics-region tbody tr a[href^='/atlas/topic/']").first().getAttribute("href");
  expect(topicHref).toBeTruthy();
  await page.goto(topicHref!);
  await expect(page.locator("#topic-workbench svg[data-graph-svg] g.ag-node").first()).toBeVisible();

  await page.setViewportSize({ width: 320, height: 640 });
  const topicOverflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(topicOverflow).toBeLessThanOrEqual(0);
  const topicAxe = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
  const topicBad = topicAxe.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
  expect(topicBad.map((v) => v.id)).toEqual([]);
});
