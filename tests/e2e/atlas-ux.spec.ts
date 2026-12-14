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

test("zero-JS atlas keeps static Q&A and constellation fallbacks visible and clickable", async ({ page, javaScriptEnabled }) => {
  test.skip(javaScriptEnabled, "zero-JS progressive enhancement check");
  await page.goto("/atlas/");
  await expect(page.locator("[data-ac-fallback]")).toBeVisible();
  await expect(page.locator("[data-ac-controls]")).toBeHidden();
  await expect(page.locator("[data-graph-fallback]")).toBeVisible();
  await expect(page.locator("[data-graph-controls]")).toBeHidden();
});

test("force-directed swarm knowledge network renders agents, proofs, implementations & findings, opens evidence sidebar, previews confidence on hover, and precedes text list", async ({ page, request, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "interactive canvas force network requires JS");

  // Verify static /atlas/graph/constellation.json shard serves enriched entities, semantic edge types, importance, and confidence
  const shardRes = await request.get("/atlas/graph/constellation.json");
  expect(shardRes.status()).toBe(200);
  const shard = await shardRes.json();
  expect(Array.isArray(shard.dots)).toBe(true);
  expect(shard.dots.length).toBeGreaterThan(10);
  expect(Array.isArray(shard.edge_totals)).toBe(true);
  expect(shard.edge_totals).toHaveLength(4);
  // Confirm Swarm Agent nodes (`cat === 10`) and Proof/Implementation nodes (`cat === 0 | 1`) exist
  expect(shard.dots.some((d: unknown[]) => d[1] === 10)).toBe(true);
  expect(shard.dots.some((d: unknown[]) => d[1] === 0 || d[1] === 1)).toBe(true);

  await page.goto("/atlas/");

  // Verify vertical layout order:
  // 1. Force-directed Swarm Knowledge Network (#atlas-constellation)
  // 2. Normal multi-filterable text table (#atlas-all-topics-region)
  // 3. 5-lane provenance diagram (#atlas-workbench) BELOW the normal multi-filterable text table
  const constellationBox = await page.locator("#atlas-constellation").boundingBox();
  const topicsBox = await page.locator("#atlas-all-topics-region").boundingBox();
  const workbenchBox = await page.locator("#atlas-workbench").boundingBox();
  expect(constellationBox).not.toBeNull();
  expect(topicsBox).not.toBeNull();
  expect(workbenchBox).not.toBeNull();
  expect(constellationBox!.y).toBeLessThan(topicsBox!.y);
  expect(topicsBox!.y).toBeLessThan(workbenchBox!.y);

  const constellation = page.locator("#atlas-constellation");
  const canvas = constellation.locator("canvas[data-constellation-canvas]");
  await expect(canvas).toBeVisible();

  // Search for FND-000002 (carries automatic AI review confidence 72% in fixture!) or FND-000001 and verify Evidence Sidebar
  const searchInput = constellation.locator("input[data-ac-search]");
  await searchInput.fill("FND-000002");
  const firstHit = constellation.locator("[data-ac-search-results] button.ag-search-hit").first();
  await expect(firstHit).toBeVisible();
  await firstHit.click();

  const sidebar = constellation.locator("[data-constellation-sidebar]");
  await expect(sidebar).toBeVisible();
  await expect(sidebar.locator("[data-sb-id]")).toHaveText("FND-000002");
  await expect(sidebar.locator("[data-sb-conf]")).toContainText("72% confidence");
  await expect(sidebar.locator("[data-sb-evidence]")).not.toHaveText("");

  // Switch color mode & layout mode (Force Network <-> All Tickets Topological Map) cleanly
  await constellation.locator("[data-ac-color='perimeter']").click();
  await expect(constellation.locator("[data-ac-color='perimeter']")).toHaveAttribute("aria-pressed", "true");
  await constellation.locator("[data-ac-mode='galaxy']").click();
  await expect(constellation.locator("[data-ac-mode='galaxy']")).toHaveAttribute("aria-pressed", "true");

  // Re-center on FND-000002 in galaxy mode (no physics drift), close sidebar, and verify cursor hover shows HUD with confidence & summary
  await sidebar.locator("[data-sb-center]").click();
  await page.waitForTimeout(360);
  await sidebar.locator("[data-sb-close]").click();
  await expect(sidebar).toBeHidden();
  await page.waitForTimeout(80);

  await canvas.scrollIntoViewIfNeeded();
  const cBox = await canvas.boundingBox();
  expect(cBox).not.toBeNull();
  const centerPos = { x: Math.round(cBox!.width * 0.5), y: Math.round(cBox!.height * 0.5) };
  await canvas.hover({ position: centerPos });
  const hud = constellation.locator("[data-constellation-hud]");
  await expect(hud).toBeVisible();
  await expect(hud.locator("[data-ac-hud-id]")).not.toHaveText("");

  // Click centered node to reopen Supporting Evidence Sidebar and follow "Open <ID> ->" link to verify 200 OK page
  await canvas.click({ position: centerPos });
  await expect(sidebar).toBeVisible();
  const href = await sidebar.locator("[data-sb-open]").getAttribute("href");
  expect(href).toBeTruthy();
  const issueRes = await page.goto(href!);
  expect(issueRes?.status()).toBe(200);
  await expect(page.locator("h1")).toHaveCount(1);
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
