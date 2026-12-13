import AxeBuilder from "@axe-core/playwright";
import { expect, test, type Locator, type Page } from "@playwright/test";

// The "What is SHRINCS?" primer (site/src/pages/shrincs/index.astro): fifteen sections, twenty-two figures
// (site/src/components/shrincs/), ten of them stepped. Every test also runs in the no-JavaScript project unless it
// says it needs scripts. How the step controls behave is in steps.spec.ts; what each figure states, number by number,
// is in shrincs-figs.spec.ts.
const ROUTE = "/shrincs/";

// Figures in page order: the number of a figure is its place in this list. `steps` is set for a stepped figure.
const FIGS: { id: string; steps?: number }[] = [
  { id: "fig-anatomy" },
  { id: "fig-ecc-steps", steps: 5 },
  { id: "fig-ecc-vs-hash" },
  { id: "fig-chain-steps", steps: 9 },
  { id: "fig-reuse", steps: 6 },
  { id: "fig-checksum" },
  { id: "fig-merkle-steps", steps: 6 },
  { id: "fig-two-paths" },
  { id: "fig-seed-derive", steps: 7 },
  { id: "fig-keys" },
  { id: "fig-stateful-walk", steps: 7 },
  { id: "fig-stateful-bytes" },
  { id: "fig-shapes" },
  { id: "fig-growth" },
  { id: "fig-state-flow", steps: 8 },
  { id: "fig-fors", steps: 6 },
  { id: "fig-hypertree-walk", steps: 7 },
  { id: "fig-stateless-bytes" },
  { id: "fig-sign-tx-steps", steps: 9 },
  { id: "fig-trust" },
  { id: "fig-sha256-in-bitcoin" },
  { id: "fig-timeline" },
];
const STEPPED = FIGS.filter((f) => f.steps !== undefined);
const SECTIONS = ["signatures", "today", "one-time", "merkle", "shrincs", "keys", "stateful", "state", "stateless", "transaction", "trust", "history",
  "status", "under-review", "sources"];
// Anchors other pages and older links may still point at.
const KEPT_ANCHORS = ["which-path", "sizes", "proof-of-work", "pinned-files", "publications", "fig-one-time", "fig-merkle", "fig-sign-tx", "on-this-page"];

// A permalink into a repository at a full commit; a link to a section of AGENTS.md; the bug form.
const PINNED = /^https:\/\/github\.com\/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+\/blob\/([0-9a-f]{40})\/[^#?]+(#[a-z0-9_-]+)?$/;
const AGENTS = /^https:\/\/github\.com\/[^/]+\/[^/]+\/blob\/main\/AGENTS\.md#[a-z0-9-]+$/;
const BUG_FORM = /^https:\/\/github\.com\/[^/]+\/[^/]+\/issues\/new\?template=bug\.yml$/;
// Assembled from pieces so that this file does not contain the words it forbids.
const BANNED = new RegExp(`${["quan", "tum"].join("")}|${["P", "QC"].join("")}`, "i");

const hrefsOf = (loc: Locator) => loc.evaluateAll((as) => as.map((a) => a.getAttribute("href") ?? ""));
const texts = (loc: Locator) => loc.evaluateAll((els) => els.map((e) => (e.textContent ?? "").replace(/\s+/g, " ").trim()));
const overflowX = (page: Page) => page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);

// ---------------------------------------------------------------- the page

test("one h1, a three-sentence answer, one quiet status line, and the error route as the last line", async ({ page }) => {
  const res = await page.goto(ROUTE);
  expect(res?.status()).toBe(200);
  await expect(page).toHaveTitle(/^What is SHRINCS\?/);
  await expect(page.locator("h1")).toHaveCount(1);
  await expect(page.locator("h1")).toHaveText("What is SHRINCS?");
  const head = page.locator("main#main .primer-head");
  await expect(head.locator(".eyebrow")).toHaveCount(0);
  // The answer: three sentences, each with its source.
  const lede = head.locator(".primer-lede");
  expect(await lede.evaluate((p) => (p.textContent ?? "").split(/\.\s+(?=[A-Z])/).length)).toBe(3);
  await expect(lede.locator("a")).toHaveCount(3);
  // The status is one line of text, not a box: a draft, an unfinished proof, an operator-written orientation.
  const status = head.locator("[data-primer-status]");
  await expect(status).toHaveCount(1);
  await expect(status).toContainText("A draft proposal; its security proof is not finished");
  await expect(status).toContainText("orientation written by the site's operator");
  await expect(status).toContainText(`${FIGS.length} figures, ${STEPPED.length} of which play step by step`);
  await expect(status.locator("a[href='/learn/']")).toHaveCount(1);
  expect(await status.evaluate((el) => { const s = getComputedStyle(el); return [s.borderLeftWidth, s.borderRightWidth, s.backgroundColor]; }))
    .toEqual(["0px", "0px", "rgba(0, 0, 0, 0)"]);
  // The last thing in the page body is the one-line route for reporting an error.
  const report = page.locator("main#main [data-report-error]");
  await expect(report).toHaveCount(1);
  expect(await report.evaluate((el) => el === el.parentElement?.lastElementChild)).toBe(true);
  const [form] = await hrefsOf(report.locator("a").first());
  expect(form).toMatch(BUG_FORM);
  await expect(report.locator("a[href='/join/#bugs']")).toHaveCount(1);
});

test("the forbidden words appear nowhere in the built page", async ({ page }) => {
  await page.goto(ROUTE);
  expect(await page.locator("main#main").innerText()).not.toMatch(BANNED);
  expect(await page.content()).not.toMatch(BANNED);
  // The idea is named the way this site names it.
  await expect(page.locator("main#main")).toContainText(/post elliptic curve cryptography/i);
});

test("fifteen numbered sections in teaching order; the page ends with what is under review, then sources", async ({ page }) => {
  await page.goto(ROUTE);
  const ids = await page.locator("main#main [data-primer-section] > .primer-sec-head > h2").evaluateAll((hs) => hs.map((h) => h.id));
  expect(ids).toEqual(SECTIONS);
  expect(ids.slice(-2)).toEqual(["under-review", "sources"]);
  // Sentence case: no heading is written in capitals, and none ends with a full stop.
  for (const text of await page.locator("main#main :is(h2, h3)").allInnerTexts()) {
    expect(text, text).not.toMatch(/^[^a-z]+$/);
    expect(text, text).not.toMatch(/\.$/);
  }
  for (const id of KEPT_ANCHORS) await expect(page.locator(`#${id}`), id).toHaveCount(1);
  // Short text: no paragraph of a section is longer than five sentences.
  const long = await page.locator("main#main .primer-col > p, main#main .primer-sec > p").evaluateAll((ps) =>
    ps.map((p) => (p.textContent ?? "").replace(/\s+/g, " ").trim()).filter((t) => t.split(/[.?!]\)?\s+(?=[A-Z])/).length > 5));
  expect(long).toEqual([]);
});

test("\"On this page\": both lists hold the same anchors, and every anchor resolves to a section heading", async ({ page }) => {
  await page.goto(ROUTE);
  const side = await hrefsOf(page.locator("nav[data-toc='side'] a"));
  const top = await hrefsOf(page.locator("details[data-toc='top'] a"));
  expect(side).toEqual(SECTIONS.map((id) => `#${id}`));
  expect(top).toEqual(side);
  for (const href of side) await expect(page.locator(`h2${href}`), href).toHaveCount(1);
  // Quiet: a plain list, not a row of tabs or buttons.
  await expect(page.locator("#on-this-page [role='tab'], #on-this-page [role='tablist'], #on-this-page button")).toHaveCount(0);
  // Every section header links back to the list.
  expect(await hrefsOf(page.locator("main#main .primer-sec-head > a.primer-up"))).toEqual(SECTIONS.map(() => "#on-this-page"));
  // On a desktop the list sits beside the page head; on a phone it is a closed fold under it.
  await page.setViewportSize({ width: 1440, height: 900 });
  await expect(page.locator("nav[data-toc='side']")).toBeVisible();
  await expect(page.locator("details[data-toc='top']")).toBeHidden();
  const h1 = await page.locator("h1").boundingBox();
  const nav = await page.locator("nav[data-toc='side']").boundingBox();
  expect(nav!.x).toBeGreaterThan(h1!.x + 600);
  expect(nav!.y).toBeLessThan(h1!.y + 60);
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(page.locator("nav[data-toc='side']")).toBeHidden();
  await expect(page.locator("details[data-toc='top']")).toBeVisible();
  expect(await page.locator("details[data-toc='top']").evaluate((d) => (d as HTMLDetailsElement).open)).toBe(false);
});

// ---------------------------------------------------------------- the figures

test("twenty-two numbered figures in page order, ten of them stepped; each has a caption, an accessible name and a reference from the text", async ({ page }) => {
  await page.goto(ROUTE);
  expect(FIGS).toHaveLength(22);
  expect(STEPPED).toHaveLength(10);
  const figs = page.locator("main#main figure.fig");
  expect(await figs.evaluateAll((fs) => fs.map((f) => f.id))).toEqual(FIGS.map((f) => f.id));
  expect(await page.locator("main#main figure.fig[data-steps]").evaluateAll((fs) => fs.map((f) => f.id))).toEqual(STEPPED.map((f) => f.id));
  for (const [i, f] of FIGS.entries()) {
    const fig = page.locator(`#${f.id}`);
    // Numbered by its place on the page.
    await expect(fig.locator(".fig-title"), f.id).toContainText(new RegExp(`^Fig\\. ${i + 1} · \\S`));
    // An accessible name for the frame, and one for the drawing inside it.
    const labelledby = await fig.getAttribute("aria-labelledby");
    const named = labelledby ? ((await page.locator(`[id="${labelledby}"]`).textContent()) ?? "").trim().length > 0 : ((await fig.getAttribute("aria-label")) ?? "").length > 0;
    expect(named, `${f.id}: figure name`).toBe(true);
    // A drawing is described in words; a picture outside a described drawing is hidden from assistive technology.
    // (A figure made of real text, such as the comparison of Fig. 2, needs no description.)
    const drawings = await fig.locator("[role='img']").evaluateAll((els) => els.map((el) => (el.getAttribute("aria-label") ?? "").length));
    for (const len of drawings) expect(len, `${f.id}: drawing name`).toBeGreaterThan(40);
    const loose = await fig.locator("svg").evaluateAll((svgs) => svgs.filter((s) => !s.closest("[role='img'], [aria-hidden='true']")).length);
    expect(loose, `${f.id}: pictures without a description`).toBe(0);
    // One caption voice: what the figure shows, then "Source:" and at least one link.
    const cap = fig.locator("figcaption");
    await expect(cap, f.id).toHaveCount(1);
    const text = ((await cap.textContent()) ?? "").replace(/\s+/g, " ").trim();
    expect(text, f.id).toMatch(/^[A-Z].{40,}\. Source: .+[.?]$/);
    // One sentence says what the figure shows; everything after it is the source line.
    expect(text.split(". Source: ")[0]!.split(/[.?!]\s+(?=[A-Z])/).length, `${f.id}: one sentence before "Source:"`).toBe(1);
    expect(await cap.locator("a").count(), `${f.id}: caption links`).toBeGreaterThan(0);
    // The text refers to it by number.
    const refs = page.locator(`main#main a.figref[href="#${f.id}"]`);
    expect(await refs.count(), `${f.id}: reference`).toBeGreaterThan(0);
    await expect(refs.first()).toHaveText(new RegExp(`^Fig\\.\\s${i + 1}$`));
    // Stepped figures declare their steps; static ones have no controls.
    if (f.steps !== undefined) await expect(fig, f.id).toHaveAttribute("data-steps-count", String(f.steps));
    else await expect(fig.locator("[data-steps-controls]"), f.id).toHaveCount(0);
  }
  // No figure refers to another by a number that is not on the page.
  const mentioned = await page.locator("main#main").evaluate((m) => [...(m.textContent ?? "").matchAll(/Figs?\.\s(\d+)/g)].map((x) => Number(x[1])));
  for (const n of mentioned) expect(n).toBeLessThanOrEqual(FIGS.length);
});

test("the figures are one set: one way to say \"drawn small\", folded reference tables, labels in sentence case, no text under 13px, no inline styles", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto(ROUTE);
  // Every step carries its own reading time (the pace is tested in steps.spec.ts); no figure-wide interval is left.
  await expect(page.locator("figure[data-steps][data-steps-interval]")).toHaveCount(0);
  expect(await page.locator("figure[data-steps] [data-steps-text]:not([data-steps-ms])").count()).toBe(0);
  // "Drawn small:" is one device: a bold lead-in on a line of its own, in every figure that draws a toy.
  const small = await page.locator("main#main figure.fig .fx-small > b:first-child").allInnerTexts();
  expect(small.length).toBeGreaterThanOrEqual(8);
  for (const t of small) expect(t).toMatch(/^Drawn (small|to scale):$/);
  // Reference tables are folded away under the drawing: closed until the reader opens them.
  const folds = page.locator("main#main figure.fig details.fx-more");
  expect(await folds.count()).toBeGreaterThanOrEqual(10);
  expect(await folds.evaluateAll((ds) => ds.filter((d) => (d as HTMLDetailsElement).open).length)).toBe(0);
  // Capitals are for the figure header alone.
  const upper = await page.locator("main#main figure.fig *").evaluateAll((els) => els
    .filter((el) => getComputedStyle(el).textTransform === "uppercase" && !el.closest(".fig-head") && (el.textContent ?? "").trim() !== "")
    .map((el) => (el.textContent ?? "").trim().slice(0, 30)));
  expect(upper).toEqual([]);
  // Small text stops at 13px; superscripts and subscripts stop at 11px.
  const tiny = await page.locator("main#main").evaluate((root) => {
    const out: string[] = [];
    const walk = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    while (walk.nextNode()) {
      const parent = walk.currentNode.parentElement;
      if (!parent || !(walk.currentNode.textContent ?? "").trim() || parent.closest("svg")) continue;
      const cs = getComputedStyle(parent);
      const box = parent.getBoundingClientRect();
      if (cs.display === "none" || cs.visibility === "hidden" || box.width <= 1) continue;
      const least = parent.closest("sup, sub") ? 10.99 : 12.99;
      if (parseFloat(cs.fontSize) < least) out.push(`${cs.fontSize} ${(walk.currentNode.textContent ?? "").trim().slice(0, 24)}`);
    }
    return out;
  });
  expect(tiny).toEqual([]);
  // The content security policy allows neither.
  await expect(page.locator("main#main [style]")).toHaveCount(0);
  await expect(page.locator("main#main script, main#main style")).toHaveCount(0);
});

test("the step script is loaded once, from a file", async ({ page }) => {
  await page.goto(ROUTE);
  await expect(page.locator("script[src='/js/shrincs-steps.js']")).toHaveCount(1);
  await expect(page.locator("script[src*='shrincs']")).toHaveCount(1);
  await expect(page.locator("script:not([src])")).toHaveCount(0);
});

test("every stepped figure steps with its buttons, from the first step to the last and back", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "needs JS");
  await page.emulateMedia({ reducedMotion: "reduce" }); // no autoplay: the buttons alone move the step
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto(ROUTE);
  for (const f of STEPPED) {
    const fig = page.locator(`#${f.id}`);
    const n = f.steps!;
    await fig.scrollIntoViewIfNeeded();
    await expect(fig, f.id).toHaveAttribute("data-steps-ready", "");
    await expect(fig.locator("[data-steps-controls]"), f.id).toBeVisible();
    // Under reduced motion a figure rests on its complete picture; "First step" takes the reader to the start.
    await expect(fig, f.id).toHaveAttribute("data-step", String(n));
    await fig.locator("[data-steps-restart]").click();
    await expect(fig, f.id).toHaveAttribute("data-step", "1");
    await expect(fig.locator("[data-steps-counter]"), f.id).toHaveText(`1 / ${n}`);
    for (let k = 2; k <= n; k++) {
      await fig.locator("[data-steps-next]").click();
      await expect(fig, `${f.id} step ${k}`).toHaveAttribute("data-step", String(k));
      // Exactly one step text shows, and something in the drawing belongs to this step.
      await expect(fig.locator(".steps-list > li.is-current"), `${f.id} step ${k}`).toHaveCount(1);
      await expect(fig.locator(`.steps-list > li[data-steps-text="${k}"]`), `${f.id} step ${k}`).toBeVisible();
      expect(await fig.locator("[data-on].is-on").count(), `${f.id} step ${k}: parts that are on`).toBeGreaterThan(0);
    }
    await expect(fig.locator("[data-steps-counter]"), f.id).toHaveText(`${n} / ${n}`);
    // At the last step nothing is still waiting: the picture is the final one.
    await expect(fig.locator("[data-on].is-wait"), f.id).toHaveCount(0);
    await fig.locator("[data-steps-prev]").click();
    await expect(fig, f.id).toHaveAttribute("data-step", String(n - 1));
  }
});

test("with JavaScript off every step text is visible, every drawing is the final picture and the page list works", async ({ page, javaScriptEnabled }) => {
  test.skip(javaScriptEnabled, "no-JS project only");
  await page.goto(ROUTE);
  for (const f of STEPPED) {
    const fig = page.locator(`#${f.id}`);
    await expect(fig.locator("[data-steps-controls]"), f.id).toBeHidden();
    const items = fig.locator(".steps-list > li");
    await expect(items, f.id).toHaveCount(f.steps!);
    for (let k = 0; k < f.steps!; k++) {
      await expect(items.nth(k).locator(".steps-title"), `${f.id} step ${k + 1}`).toBeVisible();
      await expect(items.nth(k).locator(".steps-text"), `${f.id} step ${k + 1}`).toBeVisible();
    }
    // No state classes without the script, so nothing is dimmed.
    await expect(fig.locator(".is-wait, .is-on, .is-past"), f.id).toHaveCount(0);
  }
  await expect(page.locator("main#main figure.fig")).toHaveCount(FIGS.length);
  await expect(page.locator("main#main [data-primer-section]")).toHaveCount(SECTIONS.length);
  await page.locator("nav[data-toc='side'] a[href='#stateless']").click();
  await expect(page).toHaveURL(/#stateless$/);
  await expect(page.locator("h2#stateless")).toBeInViewport();
});

// ---------------------------------------------------------------- sources

test("every specification link points at the pinned commit; nothing links outside the pinned sources, AGENTS.md and this site", async ({ page }) => {
  await page.goto(ROUTE);
  const hrefs = await hrefsOf(page.locator("main#main a"));
  expect(hrefs.length).toBeGreaterThan(200);
  // The specification's commit, as the "What is under review" row states it.
  const [specHref] = await hrefsOf(page.locator("[data-pin-row='bip'] dt a"));
  const commit = PINNED.exec(specHref ?? "")?.[1];
  expect(commit, "the specification pin").toMatch(/^[0-9a-f]{40}$/);
  const specPath = new URL(specHref!).pathname;
  let specLinks = 0;
  for (const href of hrefs) {
    if (href.startsWith("#") || href.startsWith("/")) continue;
    if (AGENTS.test(href) || BUG_FORM.test(href)) continue;
    expect(href, href).toMatch(PINNED);
    if (new URL(href).pathname === specPath) specLinks++;
    // Never a branch name where a commit belongs.
    expect(href).not.toMatch(/\/blob\/(main|master|HEAD)\/(?!AGENTS\.md)/);
  }
  expect(specLinks).toBeGreaterThan(150);
  // Every in-page link resolves.
  for (const href of new Set(hrefs.filter((h) => h.startsWith("#")))) await expect(page.locator(`[id="${href.slice(1)}"]`), href).toHaveCount(1);
  // Every paragraph of the body carries its source: a link, or a publication cited by title and year, or it only
  // introduces the list under it.
  const bare = await page.locator("main#main .primer-sec:not([aria-labelledby='sources']):not([aria-labelledby='under-review']) .primer-col > p").evaluateAll((ps) =>
    ps.filter((p) => !p.querySelector("a") && !/\([^)]*\b(19|20)\d\d\b[^)]*\)/.test(p.textContent ?? "") && !/:\s*$/.test(p.textContent ?? ""))
      .map((p) => (p.textContent ?? "").trim().slice(0, 60)));
  expect(bare).toEqual([]);
  // The publications: thirteen, in year order, cited by title and year and not linked.
  const years = await page.locator("[data-publications] .primer-pub-y").allInnerTexts();
  expect(years).toHaveLength(13);
  expect(years).toEqual([...years].sort());
  await expect(page.locator("[data-publications] a")).toHaveCount(0);
});

test("the specification's numbers, in the side panel and in the figures", async ({ page }) => {
  await page.goto(ROUTE);
  const sizes = page.locator("[data-sizes]");
  for (const s of ["48 bytes", "548 to 4,619 bytes", "5,777 bytes", "255 to 509", "467 to 2,792"]) await expect(sizes).toContainText(s);
  await expect(page.locator("#fig-two-paths")).toContainText("548 bytes");
  await expect(page.locator("#fig-ecc-vs-hash")).toContainText("64 bytes");
  await expect(page.locator("#fig-stateless-bytes")).toContainText("5,777");
  await expect(page.locator("#fig-stateful-walk")).toContainText("4,619");
  // Seven state rules, as the specification lists them.
  await expect(page.locator("[data-state-rules] > li")).toHaveCount(7);
  // SHRINCSNET is always one prototype, never the rule.
  await expect(page.locator("#fig-sign-tx-steps figcaption")).toContainText("one prototype on a test network");
  // Words this page does not use for the stateless path or for the scheme's standing.
  const text = await page.locator("main#main").innerText();
  for (const re of [/fallback/i, /backup path/i, /emergency path/i, /private key/i, /unbreakable/i, /\bproven\b/i, /soft fork/i, /double SHA-256/i, /unlimited/i, /\breplaces\b/i])
    expect(text, String(re)).not.toMatch(re);
});

test("\"What is under review\" comes from the pins, links to every pinned version, and points to the governed explainer", async ({ page }) => {
  await page.goto(ROUTE);
  const sec = page.locator("section[aria-labelledby='under-review']");
  await expect(sec.locator("h2")).toHaveText("What is under review");
  await expect(sec.locator("[data-under-review]")).toContainText(/active baseline\s+R\d+/);
  const rows = sec.locator("[data-pins] [data-pin-row]");
  expect(await rows.count()).toBeGreaterThanOrEqual(2);
  for (const key of ["bip", "bip-impl"]) {
    const row = sec.locator(`[data-pin-row='${key}']`);
    const [href] = await hrefsOf(row.locator("dt a"));
    expect(href, key).toMatch(PINNED);
    await expect(row.locator("dd a[href^='/node/PIN-']"), key).toHaveCount(1);
  }
  const more = sec.locator(".primer-more a");
  await expect(more).toHaveText("All pinned versions →");
  await expect(more).toHaveAttribute("href", "/baseline/");
  await expect(sec.locator("a[href='/learn/']")).toHaveCount(1);
  await expect(sec).toContainText("governed, section-by-section explainer");
});

// Eight statements a review found wrong on the first version of this page, each held here to its source in the
// pinned specification (or AGENTS.md) in two ways: the right statement is on the page, with its source link, and the
// wrong one is not, in its old words or in their near variants.
test("accuracy: the reuse rule, the growth rule, the standards and the baseline are stated as their sources state them", async ({ page }) => {
  await page.goto(ROUTE);
  const main = page.locator("main#main");
  const norm = (t: string | null) => (t ?? "").replace(/\s+/g, " ").trim();
  const text = norm(await main.textContent());
  const section = (id: string) => main.locator(`section[aria-labelledby='${id}']`);
  const sectionText = async (id: string) => norm(await section(id).textContent());
  const anchors = (loc: Locator) => loc.evaluateAll((as) => as.map((a) => (a.getAttribute("href") ?? "").split("#")[1] ?? ""));

  // 1. The reuse rule (WOTS+C: the digits sum to a constant, so a second message lowers some digits, never all).
  const oneTime = await sectionText("one-time");
  expect(oneTime).toContain("because the total is fixed at least one of them is lower: in that chain it gives away a value further down");
  expect(await anchors(section("one-time").locator(".primer-col p", { hasText: "at least one of them is lower" }).locator("a.src"))).toEqual(expect.arrayContaining(["wots-schemes", "wotsc"]));
  // The figure says which chains, and they are the ones its own digits give: some of the four, not all.
  const digits = await texts(page.locator("#fig-reuse .chg-v:not(.chg-vt)"));
  const [first, second] = [digits.slice(0, 4).map(Number), digits.slice(4, 8).map(Number)];
  const lowered = first.flatMap((d, c) => (second[c]! < d ? [c + 1] : []));
  expect(lowered.length).toBeGreaterThan(0);
  expect(lowered.length).toBeLessThan(4);
  await expect(page.locator("#fig-reuse .steps-list > li").nth(1)).toContainText(`in chains ${lowered.slice(0, -1).join(", ")} and ${lowered.at(-1)} they are lower than anything the first signature showed`);
  expect(text).not.toMatch(/reveals? (?:more|lower values?|a lower value) (?:of|on|in) (?:every|each|all)\b/i);
  expect(text).not.toMatch(/\b(?:more of|lower (?:values? )?(?:on|in)) (?:every|each|all)(?: of)?(?: the)? chains?\b/i);

  // 2. The unbalanced tree grows by 16 or 17 bytes per signature, except the last (FXMSS_SHAPE_UNBALANCED and its
  //    footnote). Every statement of the rule on the page, in text or in a text alternative, carries the exception,
  //    or is a range of counters that stops before the last one.
  const rule = await main.evaluate((root) => {
    const tidy = (t: string) => t.replace(/\s+/g, " ").trim();
    const out: string[] = [];
    for (const el of root.querySelectorAll("*")) {
      const label = el.getAttribute("aria-label") ?? "";
      if (label.includes("16 or 17")) out.push(tidy(label));
      if (!(el.textContent ?? "").includes("16 or 17") || [...el.children].some((c) => (c.textContent ?? "").includes("16 or 17"))) continue;
      out.push(tidy(el.textContent ?? ""));
    }
    return out;
  });
  const lastCounter = Number((await texts(page.locator("#fig-stateful-walk .fsw-bar .fsw-bar-l"))).at(-1)?.replace("Counter ", ""));
  expect(lastCounter).toBe(255);
  expect(rule.length).toBeGreaterThanOrEqual(6);
  let ranges = 0;
  for (const statement of rule) {
    const range = /^Counters (\d+) to (\d+): each 16 or 17 bytes more than the one before$/.exec(statement);
    if (range) { ranges++; expect(Number(range[2]), statement).toBeLessThan(lastCounter); continue; }
    for (const sentence of statement.match(/[^.]*16 or 17[^.]*/g) ?? []) expect(sentence, statement).toContain("except the last");
  }
  expect(ranges).toBe(1);
  // Where it is said: the text of the section, with its source, and the four figures of the stateful path.
  const grows = section("stateful").locator(".primer-col p", { hasText: "16 or 17 bytes larger" });
  await expect(grows).toContainText("is 16 or 17 bytes larger, except the last, which is the same size as the one before it");
  expect(await anchors(grows.locator("a.src"))).toContain("fxmss_shape_unbalanced");
  await expect(page.locator("#fig-two-paths .fbp-fact", { hasText: "16 or 17" })).toContainText("16 or 17 bytes more for each signature in this shape, except the last, which is the same size as the one before it. Never more than 4,619.");
  await expect(page.locator("#fig-shapes .fsh-row", { hasText: "16 or 17" }).first()).toContainText("then 16 or 17 more each time except the last, up to 4,619 at depth 255");
  await expect(page.locator("#fig-growth .fgr-read")).toContainText("Each later one is 16 or 17 bytes larger, except the last: the last two are the same size.");
  await expect(page.locator("#fig-growth figcaption")).toContainText("grows with every signature but the last");
  await expect(page.locator("#fig-stateful-walk .steps-list")).toContainText("each signature except the last is 16 or 17 bytes larger than the one before");
  // The drawing agrees with the words: the last two signatures have one size.
  const sizes = await texts(page.locator("#fig-stateful-walk .fsw-bar .fsw-bar-v"));
  expect(sizes.length).toBeGreaterThanOrEqual(4);
  expect(sizes.at(-1)).toBe("4,619 bytes");
  expect(sizes.at(-2)).toBe(sizes.at(-1));
  await expect(page.locator("#fig-growth")).toContainText("4,619 at counters 254 and 255");
  expect(text).not.toMatch(/grows? with every signature(?! but the last)/i);
  expect(text).not.toMatch(/later ones grow\b/i);

  // 3. RFC 8391 is an informational RFC: it specifies XMSS, and this page does not call it a standard.
  await expect(main.locator("[data-publications]")).toContainText("RFC 8391, “XMSS: eXtended Merkle Signature Scheme”, May 2018: an informational RFC of the Internet Research Task Force.");
  const history = await sectionText("history");
  expect(history).toContain("the stateful tree scheme XMSS, specified in 2018 in RFC 8391, an informational RFC, and the stateless scheme SLH-DSA, standardised in 2024 (FIPS 205)");
  await expect(page.locator("#fig-timeline")).toContainText("RFC 8391 specifies XMSS");
  for (const wrong of [/newer parts are standards/i, /XMSS (?:was |is |were )?standardi[sz]ed/i, /standardi[sz]e[sd]? (?:XMSS|in RFC|by RFC|as RFC)/i, /RFC 8391[,)]? (?:is |as |was )?(?:a|an|the) (?:\w+ )?standard\b/i,
    /XMSS in 2018 \(RFC 8391\)/, /(?:the XMSS standard|standard XMSS)\b/i]) expect(text, String(wrong)).not.toMatch(wrong);

  // 4. The stateless path uses the SLH-DSA algorithms with a parameter set of its own, not a standardised one
  //    (Relation to SLH-DSA). Said in both places that name the standard, never without the qualification.
  const qualified = "with a parameter set that is not one of the standardised ones";
  expect(history).toContain(`its stateless path uses the SLH-DSA algorithms ${qualified}`);
  const stateless = section("stateless").locator(".primer-col p", { hasText: "FIPS" });
  await expect(stateless).toContainText(`The algorithms are those of the SLH-DSA standard, FIPS 205, ${qualified}`);
  expect(await anchors(stateless.locator("a.src"))).toEqual(expect.arrayContaining(["relation-to-slh-dsa", "why-not-use-a-standardized-slh-dsa-parameter-set"]));
  expect(await anchors(section("history").locator(".primer-col p", { hasText: qualified }).locator("a.src"))).toContain("relation-to-slh-dsa");
  const uses = [...text.matchAll(/(?:uses the SLH-DSA algorithms|algorithms are those of the SLH-DSA standard, FIPS 205,?)([^.(]*)/g)].map((m) => m[1]!);
  expect(uses.length).toBeGreaterThanOrEqual(2);
  for (const rest of uses) expect(rest).toContain(qualified);
  expect(text).not.toMatch(/stateless path (?:is|uses) (?:a |the )?(?:standardi[sz]ed|standard) /i);

  // 5. SHRINCSNET is the integration this review looks at, a prototype nobody has reviewed: not "the one place".
  const tx = section("transaction").locator(".primer-col p", { hasText: "It defines no transaction format" });
  await expect(tx).toContainText("this section follows SHRINCSNET, the integration this review looks at: a test network that runs a prototype whose own specification says nobody has reviewed it");
  expect(await anchors(tx.locator("a.src"))).toEqual(expect.arrayContaining(["2-what-shrincsnet-is", "12-the-active-baseline-r1-and-the-as-deployed-lane"]));
  expect(text).not.toMatch(/\bthe (?:one|only|sole) (?:place|network|integration|implementation|chain)\b/i);
  expect(text).not.toMatch(/SHRINCSNET is the only\b|\bonly (?:on|in) SHRINCSNET\b/i);

  // 6. Findings filed against an earlier baseline keep it (AGENTS.md, section 1.2).
  const review = main.locator("[data-under-review]");
  await expect(review).toContainText("Findings filed against an earlier baseline keep that baseline and are not invalidated");
  const [kept] = await hrefsOf(review.locator("a.src"));
  expect(kept).toMatch(AGENTS);
  expect(kept).toMatch(/#12-the-active-baseline-r1-and-the-as-deployed-lane$/);
  const underReview = await sectionText("under-review");
  for (const wrong of [/\bno others\b/i, /\bcite (?:only )?these versions\b/i, /\bonly (?:against|to|the) (?:the )?active baseline\b/i]) expect(underReview, String(wrong)).not.toMatch(wrong);

  // 7 and 8. The captions of the one-time signature figure and of the two paths name the section every number in
  //    the figure comes from. Each pair is a number the figure shows and the section that must then be linked.
  const sourced = async (id: string, pairs: [shown: string | RegExp, anchor: string][], also: string[]) => {
    const fig = page.locator(`#${id}`);
    const linked = await anchors(fig.locator("figcaption a"));
    for (const [shown, anchor] of pairs) {
      await expect(fig, `${id}: ${shown}`).toContainText(shown);
      expect(linked, `${id}: ${shown} is from ${anchor}`).toContain(anchor);
    }
    expect(linked).toEqual(expect.arrayContaining(also));
  };
  // The old id of the one-time figure still lands on it.
  expect(await page.locator("#fig-one-time").evaluate((a) => a.nextElementSibling?.id)).toBe("fig-chain-steps");
  await sourced("fig-chain-steps", [["32 chains and digits 0 to 15", "stateful-parameters"], ["with a total of 240", "stateful-constants"], ["add up to a fixed total", "wotsc"]], ["informal-description"]);
  await sourced("fig-two-paths", [
    ["548 bytes", "overview"], ["5,777 bytes", "overview"], ["16 or 17 bytes more", "fxmss_shape_unbalanced"], ["about 1 million (depth 20)", "fxmss_shape_balanced"],
    ["5 layers of trees of height 9", "stateless-parameters"], ["about 1.1 trillion", "why-not-use-a-standardized-slh-dsa-parameter-set"],
    ["about 10.54 times smaller", "why-combine-stateful-and-stateless-signatures"], ["It is stored durably and never reused", "on-managing-state"],
    ["The leaf's height, 0 to 254", "shrincs_verify"], ["660 bytes at depth 8, 854 at depth 20, computed", "shrincs_sign"], ["few-time key", "slh-dsa"],
  ], ["hypertree-signing"]);
});

// Smaller corrections of the same review, held the same way.
test("accuracy: determinism needs the same context, the reason for SHA-256 is the specification's own, and a signature is mostly hash values", async ({ page }) => {
  await page.goto(ROUTE);
  const main = page.locator("main#main");
  const text = ((await main.textContent()) ?? "").replace(/\s+/g, " ");
  // Repeating a stateful call returns the same signature only for the same message and context (PRF_msg_sf).
  expect(text).toContain("Signing the same message and context again with the same counter is not reuse");
  await expect(page.locator("#fig-reuse details.fx-more")).toContainText("Signing the same message and context again under the same counter");
  expect(text).not.toMatch(/Signing the same message again/);
  // The specification's reason for SHA-256 is Bitcoin's consensus rules; it never mentions proof of work.
  expect(text).toContain("The specification's own reason for the choice does not mention proof of work");
  expect(text).not.toContain("gives this as its reason");
  const sha = page.locator("#fig-sha256-in-bitcoin");
  await expect(sha.locator("figcaption")).toContainText("the specification itself never mentions proof of work");
  // Wherever a sentence about proof of work carries a source, the source is not the specification's reason alone.
  const row = sha.locator("details.fx-more .fev-full-row").first();
  await expect(row).toContainText("SHRINCS uses SHA-256, which is already part of Bitcoin's consensus rules (Why SHA-256?). That Bitcoin runs it for proof of work, identifiers and Merkle roots is from the Bitcoin paper");
  expect(await row.locator("a").evaluateAll((as) => as.map((a) => (a.getAttribute("href") ?? "").split("#")[1]))).toEqual(["why-sha-256-and-not-some-newer-hash-function", "publications"]);
  // FIPS 180-2 is the edition of the standard that added SHA-256.
  await expect(main.locator("[data-publications]")).toContainText("published by NIST in August 2002: the edition of the standard that added SHA-256.");
  // A signature also holds an indicator byte, a leaf index and a counter: mostly hash values, not only.
  const cmp = page.locator("#fig-ecc-vs-hash");
  await expect(cmp.locator(".fev-sig-n")).toHaveText("mostly a list of 16-byte hash values");
  await expect(cmp.locator(".fev-pics[role='img']")).toHaveAttribute("aria-label", /bytes, mostly 16-byte hash values\.$/);
  await expect(cmp).not.toContainText(/bytes of 16-byte hash values/);
});

// ---------------------------------------------------------------- layout

test("the page uses the whole container: figures run the full width and text sits in two columns or beside a side panel", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto(ROUTE);
  const wrap = await page.locator("main#main").evaluate((m) => { const s = getComputedStyle(m); return m.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight); });
  expect(wrap).toBeGreaterThanOrEqual(1250);
  // Every figure is as wide as the container.
  for (const f of FIGS) expect((await page.locator(`#${f.id}`).boundingBox())!.width, f.id).toBeGreaterThanOrEqual(wrap - 2);
  // Every row of text has two parts side by side, and no line of text runs past the reading measure.
  const rows = page.locator("main#main .primer-row");
  expect(await rows.count()).toBeGreaterThanOrEqual(SECTIONS.length);
  const shapes = await rows.evaluateAll((rs) => rs.map((r) => {
    const kids = [...r.children].map((k) => k.getBoundingClientRect());
    return { n: kids.length, sideBySide: kids.length === 2 && Math.abs(kids[0]!.top - kids[1]!.top) < 4 && kids[1]!.left > kids[0]!.right, right: kids.length ? kids[kids.length - 1]!.right : 0 };
  }));
  for (const s of shapes) expect(s.sideBySide, JSON.stringify(s)).toBe(true);
  // The right part ends in the right third of the container: the row spans the page.
  for (const s of shapes) expect(s.right).toBeGreaterThan(40 + wrap * 0.9);
  const widest = await page.locator("main#main :is(.primer-col, .primer-sec) > p, main#main .primer-lede").evaluateAll((ps) => Math.max(...ps.map((p) => p.getBoundingClientRect().width)));
  expect(widest).toBeLessThanOrEqual(725); // 42.5rem: 72 characters of body text
  // Each section starts with its number, its heading and the link back to the list on one line.
  const heads = await page.locator("main#main .primer-sec-head").evaluateAll((hs) => hs.map((h) => h.getBoundingClientRect().height));
  for (const h of heads) expect(h).toBeLessThan(60);
});

for (const width of [320, 390, 768, 1024, 1440, 1920]) {
  test(`at ${width}px nothing scrolls sideways and nothing leaves its figure`, async ({ page }) => {
    await page.setViewportSize({ width, height: 900 });
    await page.goto(ROUTE);
    expect(await overflowX(page)).toBeLessThanOrEqual(0);
    const out = await page.locator("main#main figure.fig").evaluateAll((figs) => {
      const bad: string[] = [];
      for (const fig of figs) {
        const box = fig.getBoundingClientRect();
        for (const el of fig.querySelectorAll<HTMLElement>("*")) {
          if (el.closest(".table-scroll, .steps-live, svg")) continue;
          const r = el.getBoundingClientRect();
          const cs = getComputedStyle(el);
          if (r.width === 0 || cs.display === "none" || cs.visibility === "hidden" || cs.position === "absolute" && cs.clipPath !== "none") continue;
          if (r.right > box.right + 1.5 || r.left < box.left - 1.5) bad.push(`${fig.id}: ${el.className || el.tagName} ${Math.round(r.left - box.left)}..${Math.round(r.right - box.left)} of ${Math.round(box.width)}`);
        }
      }
      return bad.slice(0, 8);
    });
    expect(out).toEqual([]);
  });
}

test("phone, 390px: one column in reading order, the step buttons are 44px targets, links are 24px targets", async ({ page, javaScriptEnabled }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto(ROUTE);
  expect(await overflowX(page)).toBeLessThanOrEqual(0);
  // A side panel comes after the text it belongs to.
  const order = await page.locator("main#main .primer-row--intro").evaluateAll((rs) => rs.map((r) => r.children[0]!.getBoundingClientRect().bottom <= r.children[1]!.getBoundingClientRect().top + 1));
  expect(order.every(Boolean)).toBe(true);
  const small = await page.locator("main#main :is(.primer-col, .primer-aside, .primer-sec, .primer-head) a").evaluateAll((as) => as
    .filter((a) => !a.closest("figure"))
    .map((a) => ({ h: Math.max(...[...a.getClientRects()].map((r) => r.height), 0), t: (a.textContent ?? "").trim().slice(0, 24) }))
    .filter((x) => x.h > 0 && x.h < 24));
  expect(small).toEqual([]);
  // The two controls of the page itself that a thumb has to hit: the "On this page" fold and "All pinned versions".
  expect((await page.locator("details[data-toc='top'] > summary").boundingBox())!.height).toBeGreaterThanOrEqual(44);
  expect((await page.locator(".primer-more a").boundingBox())!.height).toBeGreaterThanOrEqual(44);
  // Definition-term pin links in "What is under review" must stay >= 44px on phones (issue #2725).
  const pinDtLinks = await page.locator(".primer-pins dt a").evaluateAll((as) => as.map((a) => ({
    text: (a.textContent ?? "").trim(),
    height: Math.min(...[...a.getClientRects()].map((r) => r.height)),
  })));
  expect(pinDtLinks.length).toBeGreaterThanOrEqual(2);
  expect(pinDtLinks.filter((l) => l.height < 44)).toEqual([]);
  // A fold inside a figure is a 44px target too.
  const folds = await page.locator("main#main figure.fig details.fx-more > summary").evaluateAll((ss) => ss.map((el) => el.getBoundingClientRect().height));
  for (const h of folds) expect(h).toBeGreaterThanOrEqual(44);
  if (javaScriptEnabled) {
    const btn = page.locator("#fig-chain-steps [data-steps-next]");
    await btn.scrollIntoViewIfNeeded();
    const box = await btn.boundingBox();
    expect(box!.height).toBeGreaterThanOrEqual(44);
    expect(box!.width).toBeGreaterThanOrEqual(44);
  }
});

// ---------------------------------------------------------------- quality

test("no console errors and no blocked resources, from the first step of every figure to the last", async ({ page, javaScriptEnabled }) => {
  const errors: string[] = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));
  page.on("requestfailed", (r) => errors.push(`failed: ${r.url()}`));
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto(ROUTE);
  await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
  if (javaScriptEnabled) {
    for (const f of STEPPED) {
      await page.locator(`#${f.id} [data-steps-restart]`).click();
      const next = page.locator(`#${f.id} [data-steps-next]`);
      for (let k = 1; k < f.steps!; k++) await next.click();
      await expect(page.locator(`#${f.id}`)).toHaveAttribute("data-step", String(f.steps));
    }
  }
  expect(errors).toEqual([]);
});

for (const theme of ["dark", "light"] as const) {
  test(`a11y ${theme}: no axe violations at the first step of every figure and at the last`, async ({ page, javaScriptEnabled }) => {
    test.skip(!javaScriptEnabled, "axe needs page scripts");
    test.setTimeout(120_000);
    await page.emulateMedia({ colorScheme: theme, reducedMotion: "reduce" });
    // The key site/public/js/theme.js reads; the page must really be in the theme under test.
    await page.addInitScript((t) => { try { localStorage.setItem("shrincs-theme", t); } catch { /* storage may be blocked */ } }, theme);
    await page.goto(ROUTE);
    await expect(page.locator("html")).toHaveAttribute("data-theme", theme);
    for (const f of STEPPED) await page.locator(`#${f.id} [data-steps-restart]`).click();
    for (const f of STEPPED) await expect(page.locator(`#${f.id}`)).toHaveAttribute("data-step", "1");
    const first = await new AxeBuilder({ page }).include("main#main").analyze();
    expect(first.violations.map((v) => `${v.id}: ${v.nodes.length} (${v.nodes[0]?.target})`)).toEqual([]);
    for (const f of STEPPED) await page.locator(`#${f.id} [data-steps-last]`).click();
    for (const f of STEPPED) await expect(page.locator(`#${f.id}`)).toHaveAttribute("data-step", String(f.steps));
    const last = await new AxeBuilder({ page }).include("main#main").analyze();
    expect(last.violations.map((v) => `${v.id}: ${v.nodes.length} (${v.nodes[0]?.target})`)).toEqual([]);
  });
}
