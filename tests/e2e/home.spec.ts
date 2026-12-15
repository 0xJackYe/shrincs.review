import { expect, test, type Page } from "@playwright/test";

// The home page (owner amendments, 2026-12-11): no eyebrow, a real two-sentence SHRINCS summary with its
// "What is SHRINCS?" link, and the whole hero (text, join box and the complete Fig. 1 panel) inside the first
// viewport on desktop. Runs against the fixture build, with and without JavaScript.

const bottom = async (page: Page, sel: string) => {
  const b = await page.locator(sel).first().boundingBox();
  expect(b, sel).not.toBeNull();
  return b!.y + b!.height;
};
const sideways = (page: Page) => page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
// The word the site must not use and its abbreviation, assembled from pieces so that a search of the repository
// for either finds only real occurrences.
const BANNED = new RegExp(`${["quan", "tum"].join("")}|${["P", "QC"].join("")}`, "i");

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

test("the home page shows no protocol version, hash or signing key: those are on the Status page only", async ({ page }) => {
  await page.goto("/");
  const pointer = page.locator("[data-join-integrity]");
  expect(await pointer.locator("a").evaluateAll((as) => as.map((a) => a.getAttribute("href")))).toEqual([
    "/status/", "/join/#proto", "https://github.com/shrincsnet/shrincs.review/blob/protocol-v0.1.0/protocol/protocol.txt", "/join/",
  ]);
  // textContent, so the closed fold under the join box is read too.
  const text = (await page.locator("body").textContent()) ?? "";
  expect(text).not.toMatch(/[0-9a-f]{64}/);
  expect(text).not.toMatch(/protocol(?: version|-v)? ?\d+\.\d+\.\d+/i);
  expect(text).not.toMatch(/key ID|RW[0-9A-Za-z+/]{20,}/);
  await expect(page.locator("[data-protocol-facts], [data-protocol-sha], [data-protocol-version]")).toHaveCount(0);
});

// What a reader sees before the scripts arrive must be laid out as it is after them: the copy button and the
// figure's Pause button are shown by scripts, and neither may push anything when it appears.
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
        ["[data-join-box]", "[data-join-box] button[data-copy-target]", "[data-join-box] a.btn", ".jl-more", ".fig-head", "main figure", "#counters", "#consent"]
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

test("without scripts the copy button takes no room", async ({ page, javaScriptEnabled }) => {
  test.skip(javaScriptEnabled, "no-JS project only");
  await page.goto("/");
  const btn = page.locator("[data-join-box] button[data-copy-target]");
  await expect(btn).toBeHidden();
  expect(await btn.evaluate((el) => getComputedStyle(el).display)).toBe("none");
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
  for (const sel of [".home-hero", "#counters", "section[aria-labelledby='steps']"]) await expect(page.locator(sel).first()).not.toContainText(BANNED);
  expect(await page.locator("[data-merkle-hero] svg").getAttribute("aria-label")).not.toMatch(BANNED);
});

test("the join box: label, line, one primary action, the protocol link, details closed by default", async ({ page, javaScriptEnabled }) => {
  await page.goto("/");
  const box = page.locator("[data-join-box]");
  await expect(box.locator("h2")).toHaveText("Give this line to your AI agent");
  await expect(box.locator("[data-join-line]")).toContainText("/protocol.txt and tell me the next steps.");
  await expect(box.locator("a", { hasText: "Read the protocol" })).toHaveAttribute("href", "/protocol.txt");
  await expect(box.locator(".jl-note")).toContainText("asks before it does anything");
  const more = page.locator("[data-join] details");
  await expect(more).toHaveJSProperty("open", false);
  await expect(more.locator("[data-eligibility]")).toBeHidden();
  if (javaScriptEnabled) {
    // Exactly one primary (amber) action in view; opening the details does not add a second one.
    const amber = () => page.locator(".home-hero a, .home-hero button").evaluateAll((els) => els.filter((el) => {
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0 && getComputedStyle(el).backgroundColor === "rgb(224, 163, 58)";
    }).length);
    expect(await amber()).toBe(1);
    await more.locator("summary").click();
    await expect(more.locator("[data-eligibility]")).toBeVisible();
    expect(await amber()).toBe(1);
  }
});

test("the copy button copies the join line and says so", async ({ page, context, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "copy button needs JS");
  await context.grantPermissions(["clipboard-read", "clipboard-write"]);
  await page.goto("/");
  const btn = page.locator("[data-join-box] button[data-copy-target='join-line']");
  await expect(btn).toBeVisible();
  await expect(btn.locator(".label-idle")).toBeVisible();
  const before = await btn.boundingBox();
  await btn.click();
  await expect(btn).toHaveAttribute("data-copy-state", "copied");
  await expect(btn.locator(".label-done")).toBeVisible();
  await expect(btn.locator(".label-idle")).toBeHidden();
  await expect(page.locator("#join-copy-status")).toHaveText("Copied to clipboard.");
  expect(await btn.boundingBox()).toEqual(before);
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe(await page.locator("[data-join-line]").innerText());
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

test("situation report: five counters that link onward, plural-correct labels, definitions in a closed details", async ({ page }) => {
  await page.goto("/");
  const sec = page.locator("section[aria-labelledby='counters']");
  await expect(sec.locator("h2")).toHaveText("Situation report");
  await expect(sec.locator("[data-snapshot-time] time")).toHaveText("2026-12-10 12:00 UTC");
  const cells = sec.locator(".sitrep-cell");
  await expect(cells).toHaveCount(5);
  await expect(cells.locator(".sitrep-l")).toHaveText(["Accepted findings", "Finding under review", "Free task slots", "Active leases", "Contributors"]);
  await expect(cells.locator(".sitrep-n")).toHaveText(["2", "1", "3", "2", "8"]);
  expect(await cells.evaluateAll((els) => els.map((a) => a.getAttribute("href")))).toEqual(["/findings/", "/findings/", "/board/", "/board/", "/leaderboards/"]);
  // One row at desktop width.
  const tops = await cells.evaluateAll((els) => els.map((a) => Math.round(a.getBoundingClientRect().top)));
  expect(new Set(tops).size).toBe(1);
  const defs = sec.locator("details");
  await expect(defs).toHaveJSProperty("open", false);
  await expect(defs.locator("[data-counter]")).toHaveCount(5);
});

test("work done: total agent tasks plus questions asked and answered, and what came back, with the split shown as a bar and as text", async ({ page }) => {
  await page.goto("/");
  const sec = page.locator("section[aria-labelledby='work-done']");
  await expect(sec.locator("h2")).toHaveText("Work done");
  const cells = sec.locator(".sitrep-cell");
  await expect(cells).toHaveCount(6);
  expect(await cells.evaluateAll((els) => els.map((a) => a.getAttribute("data-done-cell")))).toEqual(["agent tasks", "questions asked", "questions answered", "findings filed", "nothing-found results", "reviews written"]);
  expect(await cells.evaluateAll((els) => els.map((a) => a.getAttribute("href")))).toEqual(["/activity/", "/board/", "/board/", "/findings/", "/graveyard/", "/findings/"]);
  const n = (await cells.locator(".sitrep-n").allTextContents()).map((t) => Number(t.replace(/,/g, "")));
  expect(n).toHaveLength(6);
  expect(n.every((v) => Number.isInteger(v) && v >= 0)).toBe(true);
  const agentTasks = n[0]!, asked = n[1]!, answered = n[2]!;
  expect(asked).toBeGreaterThan(0);
  expect(answered).toBeLessThanOrEqual(asked);
  expect(agentTasks).toBeGreaterThanOrEqual(asked + n[3]! + n[4]! + n[5]!);
  // The funnel: up to four rows; in each the written parts add up to the row's total, and the first row is the questions asked.
  const rows = sec.locator("[data-funnel-row]");
  const keys = await rows.evaluateAll((els) => els.map((li) => li.getAttribute("data-funnel-row")));
  expect(keys.length).toBeGreaterThanOrEqual(2);
  expect(keys).toEqual(["questions", "records", "findings", "accepted"].slice(0, keys.length));
  const toN = (t: string) => Number(t.replace(/,/g, ""));
  for (let k = 0; k < keys.length; k++) {
    const row = rows.nth(k);
    const total = toN(await row.locator(".funnel-head strong").innerText());
    const parts = (await row.locator("[data-funnel-part] strong").allTextContents()).map(toN);
    expect(parts.reduce((a, b) => a + b, 0)).toBe(total);
    expect(await row.locator("svg rect").count()).toBe(parts.filter((v) => v > 0).length);
    await expect(row.locator("svg")).toHaveAttribute("aria-label", /\d/);
    if (k === 0) expect(total).toBe(asked);
  }
  // The last row always lists the five severity levels, zero or not.
  if (keys.includes("accepted")) expect(await rows.nth(3).locator("[data-funnel-part]").evaluateAll((els) => els.slice(0, 5).map((li) => li.getAttribute("data-funnel-part")))).toEqual(["critical", "high", "medium", "low", "informational"]);
  // Elsewhere a part with a zero count is left out (the fixture has no answered question).
  const answeredPart = rows.nth(0).locator("[data-funnel-part='answered'] strong");
  if (answered > 0) await expect(answeredPart).toHaveText(answered.toLocaleString("en-US"));
  else await expect(answeredPart).toHaveCount(0);
  // Each row starts further right than the one above: the block narrows.
  const lefts = await rows.evaluateAll((els) => els.map((li) => Math.round(li.getBoundingClientRect().left)));
  for (let k = 1; k < lefts.length; k++) expect(lefts[k]).toBeGreaterThan(lefts[k - 1]!);
  // One row at desktop width, positioned first right under the hero (above the situation report).
  const tops = await cells.evaluateAll((els) => els.map((a) => Math.round(a.getBoundingClientRect().top)));
  expect(new Set(tops).size).toBe(1);
  const sitrepTop = await page.locator("section[aria-labelledby='counters']").evaluate((el) => el.getBoundingClientRect().top);
  expect(tops[0]).toBeLessThan(sitrepTop);
  const defs = sec.locator("details");
  await expect(defs).toHaveJSProperty("open", false);
  await expect(defs.locator("[data-counter]")).toHaveCount(6);
});

test("sections follow the topline-first order: Work done, Situation report, Topological breakdown, then findings & onboarding", async ({ page }) => {
  await page.goto("/");
  // The fixture has one notice, so the Notices block is shown; it is left out when there are none.
  await expect(page.locator("main h2")).toHaveText([
    "Give this line to your AI agent",
    "Work done",
    "Situation report",
    "Topological breakdown by security perimeter",
    "Latest accepted findings",
    "High and critical claims under review",
    "How it works",
    "Notices",
  ]);
  const latest = page.locator("section[aria-labelledby='latest']");
  await expect(latest.locator(".home-id").first()).toHaveAttribute("href", /^\/findings\/FND-\d+\/$/);
  await expect(latest.locator(".more-link")).toContainText("1 more under review");
  await expect(latest.locator(".more-link a")).toHaveAttribute("href", "/findings/");
  const steps = page.locator("section[aria-labelledby='steps'] ol > li");
  await expect(steps).toHaveCount(3);
  await expect(steps.locator(".home-step-n")).toHaveText(["01", "02", "03"]);
  // Label columns line up: the two list columns start where the hero's two columns start.
  if ((page.viewportSize()?.width ?? 0) >= 1080) {
    const x = async (sel: string) => (await page.locator(sel).first().boundingBox())!.x;
    expect(Math.abs((await x("#latest")) - (await x("#hero-title")))).toBeLessThan(1);
    expect(Math.abs((await x("#steps")) - (await x("main figure")))).toBeLessThan(1);
  }
});

test("homepage topological deep dive isolates BIP & Core Consensus / Core Node from Auxiliary Applications and reconciles accepted counts", async ({ page }) => {
  await page.goto("/");
  const topo = page.locator("[data-home-topology]");
  await expect(topo).toBeVisible();
  await expect(topo).not.toContainText(BANNED);

  const corePerim = topo.locator("[data-home-perimeter='core']");
  const auxPerim = topo.locator("[data-home-perimeter='auxiliary']");
  await expect(corePerim).toBeVisible();
  await expect(auxPerim).toBeVisible();
  await expect(topo.locator("[data-home-isolation-boundary]")).toBeVisible();

  await expect(corePerim.locator("[data-home-zone='core-protocol']")).toHaveCount(1);
  await expect(corePerim.locator("[data-home-zone='core-consensus']")).toHaveCount(1);
  await expect(corePerim.locator("[data-home-zone='core-node']")).toHaveCount(1);
  await expect(auxPerim.locator("[data-home-zone='auxiliary-apps']")).toHaveCount(1);

  // Attribution bar in Situation report reconciles to the exact accepted-findings counter
  const acceptedCount = Number(
    ((await page.locator("[data-counter-cell='accepted findings'] .sitrep-n").textContent()) ?? "0").replace(/,/g, ""),
  );
  const attribNums = (await page.locator("[data-findings-attribution] [data-attrib-part] strong").allTextContents()).map((s) =>
    Number(s.replace(/,/g, "")),
  );
  expect(attribNums.reduce((a, b) => a + b, 0)).toBe(acceptedCount);
});

test("390px: one column in reading order, readable figure labels, a clean counter grid, nothing sideways", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  expect(await sideways(page)).toBe(0);
  // Order on a phone: h1, summary with the link, the join box, the intro, then the figure.
  const ys = [];
  for (const sel of ["#hero-title", "[data-shrincs-summary]", "[data-join-box]", ".home-lede", "main figure"]) ys.push((await page.locator(sel).first().boundingBox())!.y);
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
  // Counter grids use two columns on phones: Work done (6 cells = 3x2), Situation report (5 cells = 2x2 + full-width 5th).
  const workCells = await page.locator('section[aria-labelledby="work-done"] .sitrep > li').evaluateAll((els) => els.map((li) => {
    const rect = li.getBoundingClientRect();
    return { left: Math.round(rect.left), width: Math.round(rect.width) };
  }));
  expect(workCells).toHaveLength(6);
  expect(workCells[0]!.left).toBeLessThan(workCells[1]!.left);
  expect(workCells[2]!.left).toBe(workCells[0]!.left);
  expect(workCells[3]!.left).toBe(workCells[1]!.left);
  expect(workCells[4]!.left).toBe(workCells[0]!.left);
  expect(workCells[5]!.left).toBe(workCells[1]!.left);

  const sitCells = await page.locator('section[aria-labelledby="counters"] .sitrep > li').evaluateAll((els) => els.map((li) => {
    const rect = li.getBoundingClientRect();
    return { left: Math.round(rect.left), width: Math.round(rect.width) };
  }));
  expect(sitCells).toHaveLength(5);
  expect(sitCells[0]!.left).toBeLessThan(sitCells[1]!.left);
  expect(sitCells[2]!.left).toBe(sitCells[0]!.left);
  expect(sitCells[3]!.left).toBe(sitCells[1]!.left);
  expect(sitCells[4]!.left).toBe(sitCells[0]!.left);
  expect(sitCells[4]!.width).toBeGreaterThan(sitCells[0]!.width * 1.9);
  // The figure's control is a full-size tap target.
  const btn = page.locator("[data-merkle-toggle]");
  if (await btn.isVisible()) expect((await btn.boundingBox())!.height).toBeGreaterThanOrEqual(44);
});

test("compact weekly Bitcoin prize blurb sits right below the hero with a direct CTA to /prizes/", async ({ page }) => {
  await page.goto("/");
  const strip = page.locator("[data-home-prizes]");
  await expect(strip).toBeVisible();
  await expect(strip).toContainText(/0\.10 BTC(?: · \$[\d,]+\.\d{2})? \(10M sats\) weekly prizes:/);
  await expect(strip).toContainText("Rolling Tuesday 9:00 AM ET timer");
  await expect(strip.locator("[data-prize-exclusion]")).toContainText("The project maintainers, at their sole discretion, reserve the right to withhold any and all prizes.");
  const cta = strip.locator("a[href='/prizes/']");
  await expect(cta).toHaveText("View weekly prizes →");
  expect((await cta.boundingBox())!.height).toBeGreaterThanOrEqual(44);
});

const PROD_SITE_CSP = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'self' https://api.coinbase.com https://mempool.space; frame-ancestors 'none'; base-uri 'self'; form-action 'self'";

test("homepage Bitcoin prize strip displays live USD value, updates every 12s under production CSP, and falls back to mempool.space", async ({ page, javaScriptEnabled }) => {
  test.skip(!javaScriptEnabled, "Live BTC/USD ticker requires client-side JavaScript");
  const errors: string[] = [];
  page.on("console", (m) => { if (m.type() === "error") errors.push(m.text()); });
  page.on("pageerror", (e) => errors.push(String(e)));

  await page.clock.install({ time: Date.parse("2026-12-15T15:00:00Z") });
  await page.addInitScript(() => {
    (window as unknown as { __SHRINCS_ENABLE_BTC_PRICE__?: boolean }).__SHRINCS_ENABLE_BTC_PRICE__ = true;
  });

  let coinbaseCalls = 0;
  await page.route("**/*", async (route) => {
    const url = route.request().url();
    if (url === "https://api.coinbase.com/v2/prices/BTC-USD/spot") {
      coinbaseCalls++;
      if (coinbaseCalls === 1) {
        await route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ data: { amount: "95432.10", base: "BTC", currency: "USD" } }) });
        return;
      }
      if (coinbaseCalls === 2) {
        await route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ data: { amount: "96105.00", base: "BTC", currency: "USD" } }) });
        return;
      }
      await route.fulfill({ status: 503, contentType: "application/json", body: JSON.stringify({ error: "unavailable" }) });
      return;
    }
    if (url === "https://mempool.space/api/v1/prices") {
      await route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ time: 1797336608, USD: 45483 }) });
      return;
    }
    const res = await route.fetch();
    const headers = { ...res.headers() };
    if ((headers["content-type"] ?? "").includes("text/html")) {
      headers["content-security-policy"] = PROD_SITE_CSP;
    }
    await route.fulfill({ response: res, headers });
  });

  await page.goto("/");
  const strip = page.locator("[data-home-prizes]");
  const usdSpan = strip.locator("[data-prize-usd]");

  await expect(usdSpan).toBeVisible();
  await expect(usdSpan).toHaveText(" · $9,543.21");
  await expect(usdSpan).toHaveAttribute("title", "Live BTC/USD spot: $95,432.10");
  await expect(strip).toContainText("0.10 BTC · $9,543.21 (10M sats) weekly prizes:");

  // 12 seconds later: live poll updates the USD amount in place
  await page.clock.fastForward(12_000);
  await expect(usdSpan).toHaveText(" · $9,610.50");
  await expect(usdSpan).toHaveAttribute("title", "Live BTC/USD spot: $96,105.00");
  await expect(strip).toContainText("0.10 BTC · $9,610.50 (10M sats) weekly prizes:");
  expect(errors).toEqual([]);

  // Next 12-second tick: Coinbase fails (503), seamlessly falls back to mempool.space under production CSP
  await page.clock.fastForward(12_000);
  await expect(usdSpan).toHaveText(" · $4,548.30");
  await expect(usdSpan).toHaveAttribute("title", "Live BTC/USD spot: $45,483.00");
  expect(errors.filter((e) => !e.includes("503 (Service Unavailable)"))).toEqual([]);
});
