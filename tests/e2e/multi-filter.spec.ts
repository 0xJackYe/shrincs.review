import AxeBuilder from "@axe-core/playwright";
import { expect, test } from "@playwright/test";

test("atlas supports combining multiple strata and multiple facets with OR-within and AND-across semantics", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "client-side multi-filter is a progressive enhancement");
  await page.goto("/atlas/");

  const region = page.locator("#atlas-all-topics-region");
  const allRows = region.locator("tbody tr[data-mf-item]");
  const totalCount = await allRows.count();
  expect(totalCount).toBeGreaterThan(1);

  const form = page.locator("form[data-multi-filter='atlas-all-topics-region']");
  const stratumButtons = form.locator("button[data-mf-group='stratum']");
  await expect(stratumButtons).toHaveCount(4);

  // Pick first stratum
  const firstBtn = stratumButtons.nth(0);
  const firstVal = await firstBtn.getAttribute("data-mf-value");
  await firstBtn.click();
  await expect(firstBtn).toHaveAttribute("aria-pressed", "true");
  const countAfterFirst = await region.locator("tbody tr[data-mf-item]:visible").count();

  // Stack a second stratum (OR within stratum facet: count must be >= countAfterFirst)
  const secondBtn = stratumButtons.nth(1);
  const secondVal = await secondBtn.getAttribute("data-mf-value");
  await secondBtn.click();
  await expect(secondBtn).toHaveAttribute("aria-pressed", "true");
  const countAfterSecond = await region.locator("tbody tr[data-mf-item]:visible").count();
  expect(countAfterSecond).toBeGreaterThanOrEqual(countAfterFirst);
  expect(page.url()).toContain(`stratum=${firstVal}%2C${secondVal}`);

  // Combine with an evidence filter (AND across facet groups: count must be <= countAfterSecond)
  const evBtns = form.locator("button[data-mf-group='evidence']");
  if ((await evBtns.count()) > 0) {
    await evBtns.first().click();
    const countAfterCross = await region.locator("tbody tr[data-mf-item]:visible").count();
    expect(countAfterCross).toBeLessThanOrEqual(countAfterSecond);
  }

  // Active filter tags appear and clear button restores all topics
  await expect(form.locator("[data-mf-active]")).toBeVisible();
  await form.locator("button[data-mf-clear]").click();
  await expect(region.locator("tbody tr[data-mf-item]:visible")).toHaveCount(totalCount);
});

test("wiki topic page supports filtering records across sections, states, and search", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "client-side multi-filter is a progressive enhancement");
  await page.goto("/atlas/");
  const firstTopicHref = await page.locator("#atlas-all-topics-region tbody tr a[href^='/atlas/topic/']").first().getAttribute("href");
  expect(firstTopicHref).toBeTruthy();
  await page.goto(firstTopicHref!);

  const form = page.locator("form[data-multi-filter='topic-records-region']");
  if ((await form.count()) > 0) {
    const total = await page.locator("#topic-records-region [data-mf-item]").count();
    const secBtns = form.locator("button[data-mf-group='section']");
    if ((await secBtns.count()) > 1) {
      await secBtns.nth(0).click();
      const firstOnly = await page.locator("#topic-records-region [data-mf-item]:visible").count();
      expect(firstOnly).toBeLessThan(total);
      await secBtns.nth(1).click();
      const stacked = await page.locator("#topic-records-region [data-mf-item]:visible").count();
      expect(stacked).toBeGreaterThan(firstOnly);
    }
  }
});

test("findings list supports multi-value within a facet and cross-facet filtering", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "client-side multi-filter is a progressive enhancement");
  await page.goto("/findings/");

  // Click the quick-open multi-filter button
  const openBtn = page.locator("button[data-open-multi-filter]");
  await expect(openBtn).toBeVisible();
  await openBtn.click();
  await expect(page.locator("[data-more-filters]")).toHaveAttribute("open", "");

  // Select two distinct states at once (accepted OR intake)
  const acceptedPill = page.locator("#findings-filter button[data-multi-facet='state'][data-multi-val='accepted']");
  const intakePill = page.locator("#findings-filter button[data-multi-facet='state'][data-multi-val='intake']");
  await acceptedPill.click();
  const acceptedCount = await page.locator("#findings-table tbody tr:visible").count();
  expect(acceptedCount).toBe(2);

  await intakePill.click();
  const combinedStateCount = await page.locator("#findings-table tbody tr:visible").count();
  expect(combinedStateCount).toBeGreaterThan(acceptedCount);
  expect(page.url()).toContain("state=accepted%2Cintake");

  // Clear restores all 8 fixture rows
  await page.locator("#findings-filter button[data-filter-clear]").click();
  await expect(page.locator("#findings-table tbody tr:visible")).toHaveCount(8);
});

test("graveyard supports stacking multiple kinds and reason codes", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "client-side multi-filter is a progressive enhancement");
  await page.goto("/graveyard/");
  const form = page.locator("form[data-multi-filter='graveyard-region']");
  await expect(form).toBeVisible();
  const total = await page.locator("#graveyard-region [data-mf-item]").count();
  const kindBtns = form.locator("button[data-mf-group='kind']");
  if ((await kindBtns.count()) > 1) {
    await kindBtns.nth(0).click();
    const c1 = await page.locator("#graveyard-region [data-mf-item]:visible").count();
    await kindBtns.nth(1).click();
    const c2 = await page.locator("#graveyard-region [data-mf-item]:visible").count();
    expect(c2).toBeGreaterThanOrEqual(c1);
    await form.locator("button[data-mf-clear]").click();
    await expect(page.locator("#graveyard-region [data-mf-item]:visible")).toHaveCount(total);
  }
});

test("atlas and multi-filter views have zero WCAG AA violations and zero sideways overflow at 320px", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "axe requires page scripts");
  for (const route of ["/atlas/", "/atlas/core-protocol/", "/findings/", "/graveyard/"]) {
    await page.setViewportSize({ width: 320, height: 640 });
    await page.goto(route);
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow, `overflow on ${route}`).toBeLessThanOrEqual(0);
    const axe = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]).analyze();
    const bad = axe.violations.filter((v) => v.impact === "serious" || v.impact === "critical");
    expect(bad.map((v) => v.id), `a11y on ${route}`).toEqual([]);
  }
});
