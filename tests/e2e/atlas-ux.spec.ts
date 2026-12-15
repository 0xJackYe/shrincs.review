import { readFileSync } from "node:fs";
import { resolve } from "node:path";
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
  await expect(page.locator("#atlas-all-topics-region")).toBeVisible();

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
  await expect(page.locator("h1")).toHaveText("Swarm Knowledge Graph");
  await expect(page.locator("header nav[aria-label='Main'] a[data-nav='graph']")).toHaveAttribute("aria-current", "page");

  // And dedicated graph page links back to Knowledge Atlas (both in header nav and page action)
  const backToAtlas = page.locator("a[data-ac-back-atlas]").first();
  await expect(backToAtlas).toBeVisible();
  await expect(backToAtlas).toHaveAttribute("href", "/atlas/");
  await backToAtlas.click();
  await expect(page).toHaveURL(/\/atlas\/$/);
});

test("zero-JS dedicated graph page shows accessible static fallback with links back to text Atlas", async ({ page, javaScriptEnabled }) => {
  test.skip(javaScriptEnabled, "zero-JS progressive enhancement check");
  await page.goto("/atlas/graph/");
  await expect(page.locator("[data-ac-fallback]")).toBeVisible();
  await expect(page.locator("[data-ac-controls]")).toBeHidden();
  await expect(page.locator("[data-ac-fallback] a[href='/atlas/']")).toBeVisible();
});

test("dedicated full-screen /atlas/graph/ renders full viewport width, strictly circular nodes inside 4 circular group discs, live spread, hover HUD, evidence sidebar, and ?zone deep-linking", async ({ page, request, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "interactive canvas force network requires JS");

  // 1. Verify staticJS source & CSS strictly enforce circles (zero fillRect/strokeRect node shapes, 50% swatch radius)
  const jsSrc = readFileSync(resolve(process.cwd(), "site/public/js/atlas-constellation.js"), "utf8");
  const forceFnBody = jsSrc.split("function drawForceNetwork()")[1]?.split("function drawGalaxy40k()")[0] ?? "";
  const galaxyFnBody = jsSrc.split("function drawGalaxy40k()")[1]?.split("function drawHighlightedNeighborhood()")[0] ?? "";
  expect(forceFnBody).not.toContain("fillRect");
  expect(forceFnBody).not.toContain("strokeRect");
  expect(galaxyFnBody).not.toContain("fillRect");
  expect(galaxyFnBody).not.toContain("strokeRect");

  // 2. Verify /atlas/graph/constellation.json lays every node out inside one of 4 separate circular discs
  const shardRes = await request.get("/atlas/graph/constellation.json");
  expect(shardRes.status()).toBe(200);
  const shard = await shardRes.json();
  expect(shard.width).toBe(20000);
  expect(shard.height).toBe(16000);
  expect(Array.isArray(shard.zones)).toBe(true);
  expect(shard.zones).toHaveLength(4);

  // The 4 discs never overlap and keep a clear channel between them
  for (let a = 0; a < 4; a++) {
    const za = shard.zones[a];
    expect(za.r).toBeGreaterThan(2000);
    for (let b = a + 1; b < 4; b++) {
      const zb = shard.zones[b];
      const gap = Math.hypot(za.cx - zb.cx, za.cy - zb.cy) - za.r - zb.r;
      expect(gap).toBeGreaterThan(600);
    }
  }

  // Every sub-layer is a pie slice of its zone's disc
  for (const sb of shard.sublayers as { zone_idx: number; a0: number; a1: number }[]) {
    expect(sb.a1).toBeGreaterThan(sb.a0);
  }

  // Every dot lies strictly inside its zone's disc (not piled on the rim), and the disc is filled, not hollow
  let nearRim = 0;
  for (const d of shard.dots as [string, number, number, number, number, number][]) {
    const z = shard.zones[d[2]];
    const dist = Math.hypot(d[4] - z.cx, d[5] - z.cy);
    expect(dist).toBeLessThanOrEqual(z.r * 0.95);
    if (dist > z.r * 0.9) nearRim++;
  }
  expect(nearRim / shard.dots.length).toBeLessThan(0.15);

  // 3. Verify full-screen width breakout on a 1920x1080 desktop display (> 1800px content width, breaking out of 1440px wrap)
  await page.setViewportSize({ width: 1920, height: 1080 });
  await page.goto("/atlas/graph/");
  const graphHtml = await page.content();
  expect(graphHtml).not.toMatch(/\sstyle="/);

  const mainWidth = await page.locator("main.wrap").evaluate((el) => el.getBoundingClientRect().width);
  expect(mainWidth).toBeGreaterThanOrEqual(1880);

  const constellation = page.locator("#atlas-constellation");
  const canvas = constellation.locator("canvas[data-constellation-canvas]");
  await expect(canvas).toBeVisible();
  const initialCanvasBox = await canvas.boundingBox();
  expect(initialCanvasBox!.width).toBeGreaterThan(1800);

  // Verify every legend node swatch is 100% circular (border-radius: 50%)
  const swatchRadii = await constellation.locator(".ac-sw").evaluateAll((els) =>
    els.map((el) => getComputedStyle(el).borderRadius),
  );
  expect(swatchRadii.length).toBeGreaterThan(8);
  for (const br of swatchRadii) {
    expect(br).toBe("50%");
  }

  // Verify live Spread + control increases node spread multiplier cleanly
  await constellation.locator("[data-ac-spread='wider']").click();
  await expect(constellation.locator("[data-ac-badge]")).toContainText("spread 1.25×");

  // Search for FND-000002 (carries automatic AI review confidence 72% in fixture!) and verify Supporting Evidence Sidebar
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

  // Switch to All-Tickets Topological Map, center on FND-000002, hover circle, and verify Hover HUD
  await constellation.locator("[data-ac-color='perimeter']").click();
  await expect(constellation.locator("[data-ac-color='perimeter']")).toHaveAttribute("aria-pressed", "true");
  await constellation.locator("[data-ac-mode='galaxy']").click();
  await expect(constellation.locator("[data-ac-mode='galaxy']")).toHaveAttribute("aria-pressed", "true");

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

  // Click centered circle to reopen Supporting Evidence Sidebar and verify "Open <ID> ->" reaches 200 OK record page
  await canvas.click({ position: centerPos });
  await expect(sidebar).toBeVisible();
  const href = await sidebar.locator("[data-sb-open]").getAttribute("href");
  expect(href).toBeTruthy();
  const issueRes = await page.goto(href!);
  expect(issueRes?.status()).toBe(200);
  await expect(page.locator("h1")).toHaveCount(1);

  // 4. Verify deep-linking from /atlas/core-consensus/ -> /atlas/graph/?zone=core-consensus pre-selects Group 2 & updates Back link
  await page.goto("/atlas/core-consensus/");
  await expect(page.locator("canvas[data-constellation-canvas]")).toHaveCount(0);
  const zoneGraphBtn = page.locator("a[data-go-to-graph]").first();
  await expect(zoneGraphBtn).toHaveAttribute("href", "/atlas/graph/?zone=core-consensus");
  await zoneGraphBtn.click();
  await expect(page).toHaveURL(/\/atlas\/graph\/\?zone=core-consensus$/);
  await expect(page.locator("[data-ac-zone='1']")).toHaveAttribute("aria-pressed", "true");
  await expect(page.locator("a[data-ac-back-atlas]").first()).toHaveAttribute("href", "/atlas/core-consensus/");
});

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

  // Verify topic page is pure text lookup with direct Go-to-Graph link and zero 320px overflow / WCAG violations
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto("/atlas/");
  const topicHref = await page.locator("#atlas-all-topics-region tbody tr a[href^='/atlas/topic/']").first().getAttribute("href");
  expect(topicHref).toBeTruthy();
  await page.goto(topicHref!);
  await expect(page.locator("svg[data-graph-svg]")).toHaveCount(0);
  await expect(page.locator("a[data-go-to-graph]")).toBeVisible();

  await page.setViewportSize({ width: 320, height: 640 });
  const topicOverflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(topicOverflow).toBeLessThanOrEqual(0);
  const topicAxe = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
  const topicBad = topicAxe.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
  expect(topicBad.map((v) => v.id)).toEqual([]);
});
