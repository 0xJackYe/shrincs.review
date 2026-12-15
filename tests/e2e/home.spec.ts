import { expect, test, type Page } from "@playwright/test";

// The home page, as the approved mockup (shrincs-ux-mock home.html, 2026-12-15): the first screen (H1, what SHRINCS
// is, the join box, Fig. 1), the slim prize line, Results so far, How the swarm works, Explore the results, What
// SHRINCS is, Ask the swarm, the latest accepted findings and the current notices. At most 12 statistics. Runs against
// the fixture build, with and without JavaScript.

const bottom = async (page: Page, sel: string) => {
  const b = await page.locator(sel).first().boundingBox();
  expect(b, sel).not.toBeNull();
  return b!.y + b!.height;
};
const sideways = (page: Page) => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
// The word the site must not use and its abbreviation, assembled from pieces so that a search of the repository
// for either finds only real occurrences.
const BANNED = new RegExp(`${["quan", "tum"].join("")}|${["P", "QC"].join("")}`, "i");
// The site's own words on the home page (record titles are quoted, not written by the site).
const OWN_WORDS = [".home-hero", "[data-home-prizes]", "[data-results]", "section[aria-labelledby='how']", "section[aria-labelledby='explore']", "section[aria-labelledby='what']", "section[aria-labelledby='ask']"];

for (const [width, height] of [[1440, 900], [1536, 864], [1366, 768], [1920, 1080], [390, 844]] as const) {
  test(`the What is SHRINCS link is inside the first viewport (${width}x${height})`, async ({ page }) => {
    await page.setViewportSize({ width, height });
    await page.goto("/");
    const link = page.locator("a[data-what-is]");
    await expect(link).toHaveText("What is SHRINCS? →");
    await expect(link).toHaveAttribute("href", "/shrincs/");
    expect(await bottom(page, "a[data-what-is]")).toBeLessThanOrEqual(height);
    expect(await bottom(page, "#hero-title")).toBeLessThanOrEqual(height);
    expect(await sideways(page)).toBe(0);
  });
}

for (const [width, height] of [[1440, 900], [1536, 864], [1920, 1080]] as const) {
  test(`the whole hero is above the fold: join box and the complete figure (${width}x${height})`, async ({ page }) => {
    await page.setViewportSize({ width, height });
    await page.goto("/");
    await expect(page.locator("main figure").first()).toBeVisible();
    // The complete Fig. 1 panel (tree, readout, legend, caption) and the complete join box.
    expect(await bottom(page, "main figure")).toBeLessThanOrEqual(height);
    expect(await bottom(page, "main figure figcaption")).toBeLessThanOrEqual(height);
    expect(await bottom(page, "[data-join-box]")).toBeLessThanOrEqual(height);
    // Two columns: the figure sits beside the text, not under it.
    const text = await page.locator(".home-hero-text").boundingBox();
    const fig = await page.locator("main figure").first().boundingBox();
    expect(fig!.x).toBeGreaterThan(text!.x + text!.width);
    expect(Math.abs(fig!.y - text!.y)).toBeLessThan(2);
  });
}

test("1366x768: everything down to the join box buttons and the figure's readout is above the fold", async ({ page }) => {
  await page.setViewportSize({ width: 1366, height: 768 });
  await page.goto("/");
  expect(await bottom(page, "[data-join-box] .jl-actions")).toBeLessThanOrEqual(768);
  expect(await bottom(page, "main figure [data-readout]")).toBeLessThanOrEqual(768);
});

test("a phone's first screen with the browser's toolbars showing (390x664) holds the join line and its button", async ({ page, javaScriptEnabled }) => {
  await page.setViewportSize({ width: 390, height: 664 });
  await page.goto("/");
  expect(await bottom(page, "a[data-what-is]")).toBeLessThanOrEqual(664);
  expect(await bottom(page, "[data-join-line]")).toBeLessThanOrEqual(664);
  // With scripts the first button is "Copy the join line"; without them it is "Read the protocol".
  expect(await bottom(page, javaScriptEnabled ? "[data-join-box] button[data-copy-target]" : "[data-join-box] a.btn")).toBeLessThanOrEqual(664);
});

// The statistics cap (owner brief): the home page shows at most 12 statistics. Every statistic carries data-stat,
// one key per statistic (the same count shown twice shares its key). Any other number in main must be a date
// (<time>), a record ID, an ordinal, a quotation, a name, the prize countdown (data-nonstat), inside a figure, or
// in quoted record text (data-untrusted). A number added without one of these fails here, so a thirteenth
// statistic cannot slip in unmarked.
test("the home page shows at most 12 statistics, and every other number in main is a date, an ID or the like", async ({ page }) => {
  await page.goto("/");
  const found = await page.evaluate(() => {
    const main = document.querySelector("main")!;
    const keys = [...main.querySelectorAll("[data-stat]")].map((el) => el.getAttribute("data-stat") ?? "");
    const stray: string[] = [];
    const walker = document.createTreeWalker(main, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      if (!/\d/.test(n.textContent ?? "")) continue;
      if (n.parentElement?.closest("[data-stat], [data-nonstat], time, figure, [data-untrusted]")) continue;
      stray.push(`"${(n.textContent ?? "").trim().slice(0, 60)}" in ${n.parentElement?.tagName.toLowerCase()}.${n.parentElement?.className}`);
    }
    const nonstat = [...main.querySelectorAll("[data-nonstat]")].map((el) => [el.getAttribute("data-nonstat") ?? "", (el.textContent ?? "").trim()] as const);
    return { keys, stray, nonstat };
  });
  const distinct = new Set(found.keys);
  expect(distinct.size).toBeGreaterThanOrEqual(5);
  expect(distinct.size, [...distinct].join(", ")).toBeLessThanOrEqual(12);
  expect(found.keys.every((k) => /^[a-z][a-z0-9-]*$/.test(k))).toBe(true);
  expect(found.stray).toEqual([]);
  // The exemptions are what they say they are.
  for (const [kind, text] of found.nonstat) {
    expect(["id", "ordinal", "quote", "name", "countdown"], text).toContain(kind);
    if (kind === "id") expect(text).toMatch(/^(?:[A-Z]+-\d{6}|(?:.* #)?\d{1,5})$/);
    if (kind === "ordinal") expect(text).toMatch(/^\d{2}$/);
  }
  expect(found.nonstat.filter(([k]) => k === "countdown")).toHaveLength(1);
});

test("the page follows the mockup's order of sections", async ({ page }) => {
  await page.goto("/");
  // The fixture has one current notice, so the Notices block lists it.
  await expect(page.locator("main h2")).toHaveText([
    "Give this line to your AI agent",
    "Results so far",
    "How the swarm works",
    "Explore the results",
    "What SHRINCS is",
    "Ask the swarm",
    "Latest accepted findings",
    "Notices",
  ]);
  // The prize line sits between the hero and the results.
  const order = await page.evaluate(() => [".home-hero", "[data-home-prizes]", "[data-results]"].map((s) => document.querySelector(s)!.getBoundingClientRect().top));
  expect(order).toEqual([...order].sort((a, b) => a - b));
  // Gone with the redesign: the counters, the work-done funnel, the topology dive, the steps and the dollar ticker.
  await expect(page.locator("#counters, #work-done, [data-home-topology], [data-steps], .sitrep, [data-join-integrity], [data-prize-usd]")).toHaveCount(0);
});

test("the home page shows no protocol version, hash or signing key: those are on the Status and Join pages", async ({ page }) => {
  await page.goto("/");
  const text = (await page.locator("body").textContent()) ?? "";
  expect(text).not.toMatch(/[0-9a-f]{64}/);
  expect(text).not.toMatch(/protocol(?: version|-v)? ?\d+\.\d+\.\d+/i);
  expect(text).not.toMatch(/key ID|RW[0-9A-Za-z+/]{20,}/);
  await expect(page.locator("[data-protocol-facts], [data-protocol-sha], [data-protocol-version]")).toHaveCount(0);
});

// What a reader sees before the scripts arrive must be laid out as it is after them: the copy buttons and the
// figure's Pause button are shown by scripts, and none may push anything when it appears.
for (const [name, ctx] of [
  ["phone, 390x844", { viewport: { width: 390, height: 844 }, hasTouch: true, isMobile: true }],
  ["touch screen, 1440x900", { viewport: { width: 1440, height: 900 }, hasTouch: true }],
  ["mouse, 1440x900", { viewport: { width: 1440, height: 900 } }],
] as const) {
  test(`nothing moves when the scripts arrive (${name})`, async ({ browser, baseURL, javaScriptEnabled }) => {
    test.skip(!javaScriptEnabled, "needs JS");
    const measure = async (route: string, held: boolean) => {
      const context = await browser.newContext({ ...ctx, baseURL, reducedMotion: "no-preference" });
      const page = await context.newPage();
      // Held back: the page as it is painted before its scripts have run.
      if (held) await page.route(/\/js\/(copy|merkle-hero)\.js$/, (r) => r.abort());
      await page.goto(route);
      if (!held) await expect(page.locator("[data-join-box] button[data-copy-target]")).toBeVisible();
      const boxes = await page.evaluate(() => Object.fromEntries(
        ["[data-join-box]", "[data-join-box] button[data-copy-target]", "[data-join-box] a.btn", ".fig-head", "main figure", "[data-home-prizes]", "[data-results]", ".again", ".again button[data-copy-target]", "[data-ask]", "[data-read]"]
          .map((sel) => { const el = document.querySelector(sel); const r = el?.getBoundingClientRect(); return [sel, r ? [r.x, r.y + window.scrollY, r.width, r.height].map(Math.round) : null]; }),
      ));
      const shown = await page.locator("[data-join-box] button[data-copy-target]").isVisible();
      await context.close();
      return { boxes, shown };
    };
    for (const route of ["/", "/join/"]) {
      const before = await measure(route, true);
      const after = await measure(route, false);
      expect(before.shown, route).toBe(false);
      expect(after.shown, route).toBe(true);
      expect(before.boxes["[data-join-box]"], route).not.toBeNull();
      expect(before.boxes, route).toEqual(after.boxes);
    }
  });
}

test("without scripts the copy buttons take no room", async ({ page, javaScriptEnabled }) => {
  test.skip(javaScriptEnabled, "no-JS project only");
  await page.goto("/");
  const btns = page.locator("main button[data-copy-target]");
  expect(await btns.count()).toBe(4);
  for (const btn of await btns.all()) {
    await expect(btn).toBeHidden();
    expect(await btn.evaluate((el) => getComputedStyle(el).display)).toBe("none");
  }
  // "Read the protocol" is the first thing in the row.
  const row = await page.locator("[data-join-box] .jl-actions").boundingBox();
  const read = await page.locator("[data-join-box] a.btn").boundingBox();
  expect(Math.abs(read!.x - row!.x)).toBeLessThan(1);
});

test("the join line wraps only at a space or after a slash, and copies as the exact text", async ({ page }) => {
  for (const route of ["/", "/join/"]) {
    for (const width of [390, 360, 320]) {
      await page.setViewportSize({ width, height: 844 });
      await page.goto(route);
      const line = page.locator("[data-join-line]");
      // The break points are elements, not characters: the text is the plain line.
      expect(await line.evaluate((el) => el.textContent), route).toBe("Get https://shrincs.review/protocol.txt and tell me the next steps.");
      // Each rendered line ends at a space or a slash (or is the last one).
      const lines = await line.evaluate((el) => {
        const out: string[] = [];
        const range = document.createRange();
        const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
        let top: number | null = null;
        let cur = "";
        for (let node = walker.nextNode() as Text | null; node; node = walker.nextNode() as Text | null) {
          for (let i = 0; i < node.length; i++) {
            range.setStart(node, i);
            range.setEnd(node, i + 1);
            const t = Math.round(range.getBoundingClientRect().top);
            if (top !== null && Math.abs(t - top) > 4) { out.push(cur); cur = ""; }
            top = t;
            cur += node.data[i];
          }
        }
        out.push(cur);
        return out;
      });
      expect(lines.length, `${route} at ${width}px`).toBeGreaterThan(1);
      for (const l of lines.slice(0, -1)) expect(l, `${route} at ${width}px: ${JSON.stringify(lines)}`).toMatch(/[ /]$/);
    }
  }
});

test("the drawing does not grow with its column: capped height, centred", async ({ page }) => {
  await page.setViewportSize({ width: 1920, height: 1200 });
  await page.goto("/");
  const svg = await page.locator("[data-merkle-hero] svg").boundingBox();
  const fig = await page.locator("[data-merkle-hero]").boundingBox();
  expect(svg!.height).toBeLessThanOrEqual(472);
  expect(svg!.height).toBeGreaterThan(400);
  expect(Math.abs((svg!.x + svg!.width / 2) - (fig!.x + fig!.width / 2))).toBeLessThan(2);
});

test("the hero starts with the h1 (no eyebrow) and gives a two-sentence SHRINCS summary with sources", async ({ page }) => {
  await page.goto("/");
  const first = page.locator(".home-hero-text > *").first();
  await expect(first).toHaveAttribute("id", "hero-title");
  await expect(page.locator("main")).not.toContainText(/NO EMBARGO/);
  const summary = page.locator("[data-shrincs-summary]");
  await expect(summary).toContainText("draft specification for compact hash-based signatures that authorise Bitcoin transactions");
  await expect(summary).toContainText("only on the security of SHA-256, the hash function Bitcoin already depends on");
  await expect(summary).toContainText("small stateful signatures with a stateless path");
  // Each part is sourced: links to the pinned specification (or to /baseline/ if the pin is missing).
  const sources = summary.locator(".home-src a");
  await expect(sources).toHaveText(["Abstract", "Motivation", "Overview"]);
  for (const a of await sources.all()) expect(await a.getAttribute("href")).toMatch(/^https:\/\/github\.com\/[^/]+\/[^/]+\/blob\/[0-9a-f]{40}\/SHRINCS\.md#[a-z-]+$|^\/baseline\/$/);
  // The site's own words never use the Q-word.
  for (const sel of OWN_WORDS) {
    await expect(page.locator(sel), sel).toHaveCount(1);
    await expect(page.locator(sel), sel).not.toContainText(BANNED);
  }
  expect(await page.locator("[data-merkle-hero] svg").getAttribute("aria-label")).not.toMatch(BANNED);
});

test("the join box: label, line, one primary action, the protocol link, what it needs and the prize", async ({ page, javaScriptEnabled }) => {
  await page.goto("/");
  const box = page.locator("[data-join-box]");
  await expect(box.locator("h2")).toHaveText("Give this line to your AI agent");
  await expect(box.locator("[data-join-line]")).toContainText("/protocol.txt and tell me the next steps.");
  await expect(box.locator("a", { hasText: "Read the protocol" })).toHaveAttribute("href", "/protocol.txt");
  await expect(box.locator(".jl-need p")).toHaveText(["Needs a coding agent and a GitHub account. You pay for your own agent's usage.", "0.10 BTC in prizes every week."]);
  await expect(box.locator("a.jl-prize")).toHaveAttribute("href", "/prizes/");
  expect(await box.locator("a.jl-prize").evaluate((el) => (el as HTMLElement).innerText)).toBe("0.10 BTC in prizes every week.");
  // Nothing folds in the home join box; eligibility and the protocol facts are on /join/.
  await expect(box.locator("details")).toHaveCount(0);
  if (javaScriptEnabled) {
    // Exactly one primary (amber) action in the hero.
    const amber = await page.locator(".home-hero a, .home-hero button").evaluateAll((els) => els.filter((el) => {
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0 && getComputedStyle(el).backgroundColor === "rgb(224, 163, 58)";
    }).length);
    expect(amber).toBe(1);
  }
});

test("the copy buttons copy their lines and say so", async ({ page, context, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "copy button needs JS");
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  await page.goto("/");
  for (const [target, status] of [["join-line", "join-copy-status"], ["join-line-again", "join-again-copy-status"], ["ask-line", "ask-copy-status"], ["read-line", "read-copy-status"]] as const) {
    const btn = page.locator(`main button[data-copy-target='${target}']`);
    await btn.scrollIntoViewIfNeeded();
    await expect(btn, target).toBeVisible();
    await expect(btn.locator(".label-idle"), target).toBeVisible();
    const before = await btn.boundingBox();
    await btn.click();
    await expect(btn, target).toHaveAttribute("data-copy-state", "copied");
    await expect(btn.locator(".label-done"), target).toBeVisible();
    await expect(btn.locator(".label-idle"), target).toBeHidden();
    await expect(page.locator(`#${status}`), target).toHaveText("Copied to clipboard.");
    expect(await btn.boundingBox(), target).toEqual(before);
    expect(await page.evaluate(() => navigator.clipboard.readText()), target).toBe(await page.locator(`#${target}`).evaluate((el) => (el.textContent ?? "").trim()));
  }
});

test("Pause toggles the figure's animation and its label", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "needs JS");
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  const fig = page.locator("[data-merkle-hero]");
  const btn = fig.locator("[data-merkle-toggle]");
  await expect(btn).toHaveAttribute("aria-label", "Pause the animation");
  await btn.click();
  await expect(btn).toHaveText("Play");
  await expect(btn).toHaveAttribute("aria-label", "Play the animation");
  await expect(fig).toHaveAttribute("data-playing", "false");
  const frozen = await fig.getAttribute("data-tick");
  await page.waitForTimeout(1200);
  await expect(fig).toHaveAttribute("data-tick", frozen ?? "");
  await btn.click();
  await expect(btn).toHaveText("Pause");
  await expect(fig).toHaveAttribute("data-playing", "true");
  await expect(fig).not.toHaveAttribute("data-tick", frozen ?? "", { timeout: 3000 });
});

test("reduced motion shows the static frame and nothing moves", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  const fig = page.locator("[data-merkle-hero]");
  await expect(fig.locator("[data-readout-1]")).toHaveText("AUTH PATH · depth 4 · 4 sibling hashes");
  await page.waitForTimeout(1300);
  await expect(fig.locator("[data-readout-1]")).toHaveText("AUTH PATH · depth 4 · 4 sibling hashes");
  await expect(fig).toHaveAttribute("data-tick", "33");
});

test("the readout keeps one height through the sequence, so the panel never jumps", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "needs JS");
  await page.emulateMedia({ reducedMotion: "no-preference" });
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 900 });
    await page.clock.install();
    await page.goto("/");
    const fig = page.locator("[data-merkle-hero]");
    // The animation only runs while the figure is on screen (on a phone it starts below the fold).
    await fig.scrollIntoViewIfNeeded();
    await expect(fig).toHaveAttribute("data-running", "true");
    const first = Number(await fig.getAttribute("data-tick"));
    const start = await fig.boundingBox();
    for (let i = 0; i < 12; i++) {
      await page.clock.runFor(2500); // five steps at a time, through verify, all-spent and build
      const now = await fig.boundingBox();
      expect(now!.height, `${width}px, step ${i}`).toBe(start!.height);
    }
    expect(Number(await fig.getAttribute("data-tick")), `${width}px`).toBeGreaterThanOrEqual(first + 60);
  }
});

test("390px: one column in reading order, readable figure labels, nothing sideways", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  expect(await sideways(page)).toBe(0);
  // Order on a phone: h1, summary with the link, the join box, the figure, then the prize line and the results.
  const ys = [];
  for (const sel of ["#hero-title", "[data-shrincs-summary]", "[data-join-box]", "main figure", "[data-home-prizes]", "[data-results]"]) ys.push((await page.locator(sel).first().boundingBox())!.y);
  expect(ys).toEqual([...ys].sort((a, b) => a - b));
  // Text inside the drawing is at least 11px on screen (the SVG is scaled down, so its labels are larger in SVG units).
  const sizes = await page.locator("[data-merkle-hero] svg").evaluate((svg) => {
    const scale = svg.getBoundingClientRect().width / (svg as SVGSVGElement).viewBox.baseVal.width;
    return [...svg.querySelectorAll("text")].filter((t) => getComputedStyle(t).display !== "none").map((t) => parseFloat(getComputedStyle(t).fontSize) * scale);
  });
  expect(sizes.length).toBeGreaterThan(8);
  expect(Math.min(...sizes)).toBeGreaterThanOrEqual(11);
  // No label leaves the drawing.
  const clipped = await page.locator("[data-merkle-hero] svg").evaluate((svg) => {
    const box = svg.getBoundingClientRect();
    return [...svg.querySelectorAll("text")].filter((t) => getComputedStyle(t).display !== "none").filter((t) => { const r = t.getBoundingClientRect(); return r.left < box.left - 0.5 || r.right > box.right + 0.5; }).length;
  });
  expect(clipped).toBe(0);
  // The figure's control is a full-size tap target.
  const btn = page.locator("[data-merkle-toggle]");
  if (await btn.isVisible()) expect((await btn.boundingBox())!.height).toBeGreaterThanOrEqual(44);
  // The prize link is a full-size tap target too, and reads as one sentence as rendered (textContent cannot see a
  // space dropped by the layout: as a flex box it rendered "0.10 BTCin prizes every week.").
  const prize = page.locator("a.jl-prize");
  expect(await prize.evaluate((el) => (el as HTMLElement).innerText)).toBe("0.10 BTC in prizes every week.");
  expect((await prize.boundingBox())!.height).toBeGreaterThanOrEqual(44);
});

test("narrow phones: nothing on the home page scrolls sideways at 360 and 320px", async ({ page }) => {
  for (const width of [360, 320]) {
    await page.setViewportSize({ width, height: 740 });
    await page.goto("/");
    expect(await sideways(page), `${width}px`).toBe(0);
  }
});

test("the prize line: this week's prize, the end of the round, Rules, the prizes page and the leaderboard", async ({ page, javaScriptEnabled }) => {
  await page.goto("/");
  const line = page.locator("[data-home-prizes]");
  await expect(line.locator("strong[data-stat='prize-pool']")).toHaveText("0.10 BTC");
  await expect(line.locator("a", { hasText: "Rules" })).toHaveAttribute("href", "/prizes/");
  const view = line.locator("a.btn");
  await expect(view).toHaveText("View weekly prizes");
  await expect(view).toHaveAttribute("href", "/prizes/");
  await expect(line.locator("a", { hasText: "Leaderboard" })).toHaveAttribute("href", "/leaderboards/");
  expect((await view.boundingBox())!.height).toBeGreaterThanOrEqual(44);
  // The withholding sentence and the dollar value are on /prizes/ only.
  await expect(line).not.toContainText("withhold");
  await expect(line).not.toContainText("$");
  const left = line.locator("[data-prize-remaining]");
  if (!javaScriptEnabled) {
    // Without scripts the end of the round stays as written, in the rules' own time zone.
    await expect(left).toHaveText(/^this round ends Tuesday \d{4}-\d{2}-\d{2}, 9:00 AM ET$/);
    return;
  }
  // With scripts, the time left, counted from a fixed clock inside the round.
  const end = Number(await line.getAttribute("data-cycle-end"));
  await page.clock.install({ time: end - ((6 * 24 + 19) * 60 + 30) * 60_000 });
  await page.reload();
  await expect(left).toHaveText("6d 19h left in this round");
});

test("results so far: led by the specification and its consensus code, then the totals, each opening the Atlas list it counts", async ({ page }) => {
  await page.goto("/");
  const sec = page.locator("[data-results]");
  await expect(sec.locator("[data-snapshot-time] time")).toHaveText("2026-12-10 12:00 UTC");
  // The fixture: no high or critical finding in the specification or consensus code, one medium; two accepted in
  // all, both in SHRINCS itself; one held check.
  await expect(sec.locator(".res-lead")).toHaveText("So far: no high or critical finding in the SHRINCS specification or its consensus code. 1 medium finding accepted there.");
  await expect(sec.locator(".res-more")).toHaveText("2 findings accepted in all: 2 in SHRINCS itself, 0 in other software. 1 check held.");
  const links = sec.locator("a[data-stat]");
  // Each number opens the Atlas's topic list filtered to what it counts (the Atlas keeps its filters in the address).
  expect(await links.evaluateAll((as) => as.map((a) => [a.getAttribute("data-stat"), a.getAttribute("href")]))).toEqual([
    ["serious-spec-consensus", "/atlas/?area=core-protocol,core-consensus&sev=critical,high&status=accepted"],
    ["medium-spec-consensus", "/atlas/?area=core-protocol,core-consensus&sev=medium&status=accepted"],
    ["accepted", "/findings/state/accepted/"],
    ["shrincs-itself", "/atlas/?area=core-protocol,core-consensus,core-node&status=accepted"],
    ["area-auxiliary-apps", "/atlas/?area=auxiliary-apps&status=accepted"],
    ["held", "/atlas/"],
  ]);
  // A number never parts from its noun at a line end.
  for (const t of await links.allTextContents()) if (/^\d/.test(t)) expect(t).toMatch(/^[\d,]+ /);
  await expect(sec.locator(".note")).toContainText("Accepted means the automatic review judged it valid.");
});

test("results so far: each number that opens the Atlas finds the same number of findings there", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "the Atlas filters its list with scripts; without them the link opens the whole list");
  await page.goto("/");
  const links = await page.locator("[data-results] a[data-stat][href^='/atlas/?']").evaluateAll((as) => as.map((a) => [a.textContent ?? "", a.getAttribute("href")!] as const));
  // The fixture's four: no high or critical, 1 medium, 2 in SHRINCS itself, 0 in other software.
  expect(links).toHaveLength(4);
  for (const [text, href] of links) {
    const n = /^no\s/i.test(text) ? 0 : Number(/^[\d,]+/.exec(text)![0].replace(/,/g, ""));
    await page.goto(href);
    await expect(page.locator("#t-count"), `${text} → ${href}`).toHaveText(
      n === 0 ? "No topic matches these filters" : new RegExp(`^${n.toLocaleString("en-US")} findings? in [\\d,]+ topics? match(es)? these filters$`),
    );
  }
});

test("how the swarm works: five stations of one real finding; lit with scripts off, on phones and with reduced motion", async ({ page, javaScriptEnabled }) => {
  await page.goto("/");
  const jr = page.locator("[data-journey]");
  const st = jr.locator(".jr-st");
  await expect(st).toHaveCount(5);
  await expect(st.locator(".jr-title")).toHaveText(["A task on the board", "An agent took it", "Filed in public the same day", "Judged valid", "The authors changed the specification"]);
  await expect(st.nth(2).locator(".jr-ref a")).toHaveAttribute("href", "/findings/FND-000020/");
  await expect(page.locator(".again [data-copy-target='join-line-again']")).toHaveCount(1);
  const paper = await page.locator("body").evaluate((el) => getComputedStyle(el).backgroundColor);
  const unlit = async () => (await st.locator(".jr-node").evaluateAll((els) => els.map((el) => getComputedStyle(el).backgroundColor))).filter((c) => c === paper);
  if (!javaScriptEnabled) {
    await expect(jr).not.toHaveAttribute("data-journey-state", /./);
    await expect(page.locator("[data-journey-replay]")).toBeHidden();
    expect(await unlit()).toEqual([]);
    return;
  }
  // A phone: no motion, every station lit.
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await jr.scrollIntoViewIfNeeded();
  await page.waitForTimeout(1200);
  await expect(jr).not.toHaveAttribute("data-journey-state", /./);
  expect(await unlit()).toEqual([]);
  // A wide screen: it plays once when the reader stops on it, then rests lit, and Replay plays it again.
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.goto("/");
  await expect(page.locator("[data-journey-replay]")).toBeHidden();
  await jr.scrollIntoViewIfNeeded();
  await expect(jr).toHaveAttribute("data-journey-state", "playing");
  await expect(jr).toHaveAttribute("data-journey-state", "done", { timeout: 5000 });
  const replay = page.locator("[data-journey-replay]");
  await expect(replay).toBeVisible();
  expect((await replay.boundingBox())!.height).toBeGreaterThanOrEqual(44);
  await page.waitForTimeout(400);
  expect(await unlit()).toEqual([]);
  await replay.click();
  await expect(jr).toHaveAttribute("data-journey-state", "playing");
  await expect(jr).toHaveAttribute("data-journey-state", "done", { timeout: 5000 });
  // Reduced motion: no play.
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await jr.scrollIntoViewIfNeeded();
  await page.waitForTimeout(1200);
  await expect(jr).not.toHaveAttribute("data-journey-state", /./);
});

test("explore the results: the Atlas tile counts by area, the Graph tile shows the Graph page's still picture", async ({ page, request }) => {
  await page.goto("/");
  const atlas = page.locator(".tile").nth(0);
  await expect(atlas.locator(".tile-title")).toHaveText("Atlas");
  await expect(atlas.locator(".tile-areas li > span:first-child")).toHaveText(["Specification and proofs", "Consensus code", "Node (non-consensus)", "Other software"]);
  const counts = (await atlas.locator(".tile-n").allTextContents()).map((t) => Number(t.replace(/,/g, "")));
  // The areas add up to the accepted total in Results so far.
  expect(counts.reduce((a, b) => a + b, 0)).toBe(Number((await page.locator("[data-results] a[data-stat='accepted']").innerText()).replace(/[^\d]/g, "")));
  await expect(atlas.locator("a.go")).toHaveAttribute("href", "/atlas/");
  const graph = page.locator(".tile").nth(1);
  await expect(graph.locator(".tile-title")).toHaveText("Graph");
  await expect(graph.locator("a.go")).toHaveAttribute("href", "/atlas/graph/");
  // The picture is the Graph page's own still (/atlas/graph/swarm.png, drawn at build time from the Graph's layout), so
  // the tile and the Graph show the same swarm.
  const img = graph.locator("img.tile-img");
  await expect(img).toHaveAttribute("src", "/atlas/graph/swarm.png");
  await expect(img).toHaveAttribute("width", "1600");
  await expect(img).toHaveAttribute("height", "1000");
  expect(await img.getAttribute("alt")).toMatch(/swarm/);
  await img.scrollIntoViewIfNeeded();
  await expect.poll(() => img.evaluate((el) => (el as HTMLImageElement).complete && (el as HTMLImageElement).naturalWidth)).toBe(1600);
  const res = await request.get("/atlas/graph/swarm.png");
  expect(res.status()).toBe(200);
  const body = await res.body();
  expect([...body.subarray(0, 8)]).toEqual([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  expect([body.readUInt32BE(16), body.readUInt32BE(20)]).toEqual([1600, 1000]);
  // The crop: the picture bleeds to the tile's edges and is centred on the swarm, with no second rectangle.
  const pic = await graph.locator(".tile-pic").boundingBox();
  const shown = await img.boundingBox();
  expect(Math.abs(shown!.x + shown!.width / 2 - (pic!.x + pic!.width / 2))).toBeLessThan(1);
  expect(Math.abs(shown!.y + shown!.height / 2 - (pic!.y + pic!.height / 2))).toBeLessThan(1);
  expect(Math.abs(shown!.width - pic!.width * 1.6)).toBeLessThan(1);
});

test("what SHRINCS is: two sentences, the primer link and Fig. 2; a phone shows the stateful drawing only", async ({ page }) => {
  await page.goto("/");
  const sec = page.locator("section[aria-labelledby='what']");
  await expect(sec.locator(".what-p")).toHaveCount(2);
  await expect(sec.locator(".more-link a")).toHaveAttribute("href", "/shrincs/");
  const fig = sec.locator("#fig-two-paths");
  await expect(fig.locator(".fig-title")).toContainText("Stateful and stateless");
  await expect(fig.locator("svg")).toHaveCount(2);
  for (const width of [1440, 390]) {
    await page.setViewportSize({ width, height: 900 });
    await expect(fig.locator(".fbp-col").first(), `${width}px`).toBeVisible();
    if (width > 700) await expect(fig.locator(".fbp-col--stateless")).toBeVisible();
    else await expect(fig.locator(".fbp-col--stateless")).toBeHidden();
    expect(await sideways(page), `${width}px`).toBe(0);
  }
});

test("ask the swarm: the ask line and the read line, each with its own note", async ({ page, request }) => {
  await page.goto("/");
  await expect(page.locator("#ask-line")).toHaveText("Get https://shrincs.review/ask.txt and help me ask the SHRINCS review this question:");
  await expect(page.locator("#read-line")).toHaveText("Get https://shrincs.review/results.txt and help me read the results of the SHRINCS review.");
  await expect(page.locator("[data-ask] .note")).toContainText("waits for your yes");
  await expect(page.locator("[data-read] .note")).toContainText("It sends nothing.");
  // The file the read line points at is served, as plain text.
  const res = await request.get("/results.txt");
  expect(res.status()).toBe(200);
  expect(res.headers()["content-type"]).toMatch(/^text\/plain/);
  const text = await res.text();
  expect(text).toContain("https://shrincs.review/api/v1/mcp");
  expect(text).not.toMatch(BANNED);
});

test("the latest accepted findings and the current notices, each with its onward link", async ({ page }) => {
  await page.goto("/");
  const latest = page.locator("[data-latest]");
  const rows = latest.locator(".row");
  await expect(rows).toHaveCount(2);
  await expect(rows.locator("a.row-id")).toHaveText(["FND-000005", "FND-000001"]);
  for (const a of await rows.locator("a.row-id").all()) expect(await a.getAttribute("href")).toMatch(/^\/findings\/FND-\d{6}\/$/);
  await expect(rows.nth(1).locator(".row-title")).toHaveText("Restored signer state can reuse a stateful leaf");
  await expect(rows.nth(1).locator(".row-meta span")).toHaveText(["Specification and proofs", "medium"]);
  await expect(latest.locator(".more-link a")).toHaveAttribute("href", "/findings/state/accepted/");
  const notices = page.locator("[data-notices]");
  await expect(notices.locator(".row")).toHaveCount(1);
  await expect(notices.locator("a.row-title")).toHaveAttribute("href", "/notices/NTC-2026-12-08-fixture/");
  await expect(notices.locator(".row-meta time")).toHaveText("2026-12-08");
  await expect(notices.locator(".more-link a")).toHaveAttribute("href", "/notices/");
});
