import { expect, test } from "@playwright/test";

// Exact outcomes of the published rule (policy/quorum.yaml, checker/src/derive.ts) over the fixture records.
const cases: [string, string, string | null][] = [
  ["FND-000001", "accepted", "medium"],
  ["FND-000002", "refuted", null],
  ["FND-000003", "withdrawn", null],
  ["FND-000004", "in-review", null],
  ["FND-000005", "accepted", "informational"],
  ["FND-000006", "duplicate", null],
];

for (const [id, state, verified] of cases) {
  test(`${id} derives ${state}`, async ({ page }) => {
    await page.goto(`/findings/${id}/`);
    await expect(page.locator(`[data-state="${state}"]`).first()).toBeVisible();
    if (verified) await expect(page.locator(`[data-verified="${verified}"]`).first()).toBeVisible();
    else await expect(page.getByText(/UNVERIFIED CLAIM/).first()).toBeVisible();
  });
}

// The homepage lists accepted findings only (approved mockup, 2026-12-15): a high claim still in review, even with a
// supporting review, waits on the findings pages, and a refuted one is never listed.
test("the homepage lists the accepted findings, not a claim in review or a refuted one", async ({ page }) => {
  await page.goto("/");
  const latest = page.locator("[data-latest]");
  await expect(latest.locator('a[href*="FND-000001"]')).toBeVisible();
  await expect(latest.locator('a[href*="FND-000005"]')).toBeVisible();
  await expect(page.locator('main a[href*="FND-000004"]')).toHaveCount(0);
  await expect(page.locator('main a[href*="FND-000002"]')).toHaveCount(0);
});
