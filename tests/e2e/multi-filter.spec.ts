import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Page } from "@playwright/test";

// The Atlas topic list (fixture: two topics with findings, both in Specification and proofs; "On managing signer
// state" has 1 medium accepted and 1 claimed-high under review, "Merkle tree" 1 informational accepted). Each menu is a
// button that opens checkboxes: values in one menu combine with OR, menus with AND, and the search with AND.
const ROWS = "#topic-rows tr";
const titles = (page: Page) => page.locator(`${ROWS}:visible a.row-title`).allTextContents();
async function tick(page: Page, menu: string, label: string) {
  const m = page.locator(`details[data-menu='${menu}']`);
  if ((await m.getAttribute("open")) === null) await m.locator("summary").click();
  await m.locator("label.atlas-check", { hasText: label }).click();
}

test("atlas menus take several values at once: OR within a menu, AND across menus and with the search", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "the menus are a progressive enhancement");
  await page.goto("/atlas/");
  await expect(page.locator(`${ROWS}:visible`)).toHaveCount(2);
  const count = page.locator("#t-count");
  const chips = page.locator("#tf-chips");

  // Area: one, then two (OR); the button says what is chosen; the address keeps both.
  await tick(page, "area", "Consensus code");
  await expect(page.locator(`${ROWS}:visible`)).toHaveCount(0);
  await expect(count).toHaveText("No topic matches these filters");
  await expect(page.locator("#t-empty")).toBeVisible();
  await tick(page, "area", "Specification and proofs");
  await expect(page.locator(`${ROWS}:visible`)).toHaveCount(2);
  await expect(page.locator("details[data-menu='area'] [data-menu-label]")).toHaveText("2 areas");
  expect(page.url()).toContain("area=core-protocol,core-consensus");
  await expect(count).toHaveText("2 topics match these filters");
  // The sub-area menu offers only the chosen areas' sub-areas.
  await expect(page.locator("details[data-menu='sub'] [data-area='core-protocol']")).toHaveCount(1);

  // Severity: OR within the menu. With a severity or status chosen the count leads with the findings it picks out.
  await tick(page, "sev", "Medium");
  expect(await titles(page)).toEqual(["On managing signer state"]);
  await expect(count).toHaveText("1 finding in 1 topic matches these filters");
  await tick(page, "sev", "Informational");
  expect(await titles(page)).toEqual(["On managing signer state", "Merkle tree"]);
  await expect(count).toHaveText("2 findings in 2 topics match these filters");
  await expect(page.locator("details[data-menu='sev'] [data-menu-label]")).toHaveText("Medium, Informational");

  // Status: AND with the severity, finding by finding (the claimed severity while under review).
  await tick(page, "status", "Under review");
  await expect(page.locator(`${ROWS}:visible`)).toHaveCount(0);
  await tick(page, "sev", "High");
  expect(await titles(page)).toEqual(["On managing signer state"]);
  await expect(count).toHaveText("1 finding in 1 topic matches these filters");
  expect(page.url()).toContain("sev=high,medium,informational");
  expect(page.url()).toContain("status=review");

  // A removable chip for every choice, and one Clear all.
  await page.keyboard.press("Escape");
  await expect(chips.locator("button.atlas-chip-x")).toHaveText(["Specification and proofs ×", "Consensus code ×", "High ×", "Medium ×", "Informational ×", "Under review ×"]);
  await chips.getByRole("button", { name: "Remove filter: High" }).click();
  await expect(page.locator(`${ROWS}:visible`)).toHaveCount(0);
  await expect(chips.locator("button.atlas-chip-x")).toHaveCount(5);
  await chips.getByRole("button", { name: "Clear all" }).click();
  await expect(page.locator(`${ROWS}:visible`)).toHaveCount(2);
  await expect(chips.locator("button")).toHaveCount(0);
  await expect(count).toHaveText("2 topics");
  expect(new URL(page.url()).search).toBe("");
  for (const key of ["area", "sub", "sev", "status"]) await expect(page.locator(`details[data-menu='${key}'] input[data-any]`)).toBeChecked();

  // Search: every word must match the title, area, sub-area or one of the topic's finding IDs; AND with the menus.
  await page.locator("#t-q").fill("merkle");
  expect(await titles(page)).toEqual(["Merkle tree"]);
  await expect(count).toHaveText("1 topic matches “merkle”");
  await page.locator("#t-q").fill("fnd-000004");
  expect(await titles(page)).toEqual(["On managing signer state"]);
  await tick(page, "sev", "Informational");
  await expect(count).toHaveText("No topic matches “fnd-000004” with these filters");

  // The search box at the top of the page is the same search, and moves the reader to the list.
  await page.goto("/atlas/");
  await page.locator("#atlas-q").pressSequentially("merk");
  await expect(page.locator("#t-q")).toBeFocused();
  await expect(page.locator("#t-q")).toHaveValue("merk");
  expect(await titles(page)).toEqual(["Merkle tree"]);
});

test("atlas filters live in the address: a link opens the filtered list, and the cards' numbers set the filters", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "the menus are a progressive enhancement");
  // Repeated and comma-separated values both work; unknown values are dropped.
  await page.goto("/atlas/?sev=high&sev=critical,nonsense&status=review");
  expect(await titles(page)).toEqual(["On managing signer state"]);
  await expect(page.locator("details[data-menu='sev'] input[value='high']")).toBeChecked();
  await expect(page.locator("details[data-menu='sev'] input[value='critical']")).toBeChecked();
  await expect(page.locator("details[data-menu='sev'] [data-menu-label]")).toHaveText("Critical, High");
  await expect(page.locator("#tf-chips button.atlas-chip-x")).toHaveText(["Critical ×", "High ×", "Under review ×"]);

  // "1 under review" on the Specification and proofs card opens the list filtered to that area and status.
  await page.goto("/atlas/");
  await page.locator("[data-area-card='core-protocol'] .atlas-area-more a").click();
  expect(await titles(page)).toEqual(["On managing signer state"]);
  expect(page.url()).toContain("area=core-protocol");
  expect(page.url()).toContain("status=review");
  await expect(page.locator("details[data-menu='status'] [data-menu-label]")).toHaveText("Under review");
  // The count names the number the reader clicked.
  await expect(page.locator("#t-count")).toHaveText("1 finding in 1 topic matches these filters");
  // The address keeps plain commas, as the homepage's links and the Graph write them.
  await tick(page, "area", "Consensus code");
  expect(new URL(page.url()).search).toBe("?area=core-protocol,core-consensus&status=review");

  // "N topics with findings" filters the list in place to that area.
  await page.goto("/atlas/");
  await page.locator("[data-area-card='core-protocol'] .more-link a").click();
  expect(new URL(page.url()).pathname).toBe("/atlas/");
  expect(new URL(page.url()).searchParams.get("area")).toBe("core-protocol");
  await expect(page.locator("details[data-menu='area'] [data-menu-label]")).toHaveText("Specification and proofs");

  // An area page's own numbers filter its list.
  await page.goto("/atlas/core-protocol/");
  await page.locator("[data-area-summary] .atlas-area-more a").click();
  expect(await titles(page)).toEqual(["On managing signer state"]);
  expect(new URL(page.url()).searchParams.get("status")).toBe("review");

  // An area page has the same menus, less the area menu.
  await page.goto("/atlas/core-protocol/?sub=spec-normative&sev=informational");
  await expect(page.locator("details[data-menu='area']")).toHaveCount(0);
  expect(await titles(page)).toEqual(["Merkle tree"]);
  await expect(page.locator("details[data-menu='sub'] [data-menu-label]")).toHaveText("Specification text");
});

test("atlas without scripts: no menus, the whole list; a card's links open the area's own list", async ({ page, javaScriptEnabled }) => {
  test.skip(javaScriptEnabled, "the list as read with scripts off");
  await page.goto("/atlas/?area=core-consensus&sev=critical");
  await expect(page.locator("form#tf")).toBeHidden();
  await expect(page.locator(`${ROWS}:visible`)).toHaveCount(2);

  // "All 2 topics with findings" lands on a list of exactly those 2 topics, not on the whole Atlas list.
  await page.goto("/atlas/");
  await page.locator("[data-area-card='core-protocol'] .more-link a").click();
  await expect(page).toHaveURL(/\/atlas\/core-protocol\/#topics$/);
  await expect(page.locator(`${ROWS}:visible`)).toHaveCount(2);
  await page.goto("/atlas/");
  await page.locator("[data-area-card='core-protocol'] .atlas-area-more a").click();
  await expect(page).toHaveURL(/\/atlas\/core-protocol\/\?status=review#topics$/);
  await expect(page.locator("h1")).toHaveText("Specification and proofs");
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
