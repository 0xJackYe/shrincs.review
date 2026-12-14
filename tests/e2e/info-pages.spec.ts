import { expect, test, type Page } from "@playwright/test";

// The Join and About sections and the pages behind them: /join/, /about/ (one page; the three old About URLs keep
// answering), /status/, /notices/, /audit/, /orchestrator/, /data/, /baseline/ and /learn/.
// Owner amendment 6 of 2026-12-11 (one page per entry, no tabs), UX audit and KICKOFF19 items for these pages.

const NOTICE = "NTC-2026-12-08-fixture"; // tests/fixtures/content/notices/

const mainText = (page: Page) => page.locator("main").innerText();
const HEX64 = /^[0-9a-f]{64}$/;
// The word the site must not use, alone and with its abbreviation, assembled from pieces so that a search of the
// repository for either finds only real occurrences.
const BANNED_WORD = new RegExp(["quan", "tum"].join(""), "i");
const BANNED = new RegExp(`${BANNED_WORD.source}|${["P", "QC"].join("")}`, "i");

test.describe("about: one page", () => {
  const SECTIONS: [id: string, heading: string][] = [
    ["project", "The project"], ["independence", "Independence and conflicts"], ["governance", "Governance"], ["licenses", "Licences"],
  ];
  const OPERATIONS: [label: string, href: string][] = [
    ["Status", "/status/"], ["Notices", "/notices/"], ["Audit log", "/audit/"], ["Orchestrator", "/orchestrator/"], ["Data export", "/data/"],
  ];

  test("/about/ holds the four merged sections in order, then Operations with one line per page", async ({ page }) => {
    await page.goto("/about/");
    await expect(page.locator("main h1")).toHaveCount(1);
    await expect(page.locator("main h1")).toHaveText("About shrincs.review");
    await expect(page.locator("main h2[id]")).toHaveText([...SECTIONS.map(([, heading]) => heading), "Operations"]);
    expect(await page.locator("main h2[id]").evaluateAll((hs) => hs.map((h) => h.id))).toEqual([...SECTIONS.map(([id]) => id), "operations"]);
    // Each merged section brings its content, not just a heading.
    await expect(page.locator("[data-about='project'] [data-provenance]")).toBeVisible();
    await expect(page.locator("[data-sponsorship]")).toBeVisible();
    await expect(page.locator("[data-conflicts]")).toBeVisible();
    await expect(page.locator("[data-quorum-table]")).toBeVisible();
    await expect(page.locator("[data-decisions]")).toBeVisible();
    await expect(page.locator("[data-license-matrix]")).toBeVisible();

    const ops = page.locator("[data-operations] > li");
    await expect(ops).toHaveCount(OPERATIONS.length);
    for (const [i, [label, href]] of OPERATIONS.entries()) {
      const link = ops.nth(i).locator("a");
      await expect(link).toHaveCount(1);
      await expect(link).toHaveText(label);
      await expect(link).toHaveAttribute("href", href);
      // "One line each": a label and a short description, not a paragraph.
      expect((await ops.nth(i).innerText()).length).toBeLessThan(140);
    }
    for (const [, href] of OPERATIONS) expect((await page.request.get(href)).status()).toBe(200);
  });

  test("both licence sections agree with the active pins and keep the R0 guidance separate", async ({ page }) => {
    await page.goto("/baseline/");
    const labels = new Map<string, string>();
    for (const row of await page.locator("[data-baseline-table] tr[data-pin]").all()) {
      labels.set(await row.locator("th a").innerText(), await row.locator("td").nth(2).innerText());
    }
    expect(labels.size).toBe(4);

    for (const path of ["/about/", "/about/licenses/"]) {
      await page.goto(path);
      const active = page.locator("[data-license-matrix]");
      await expect(active.locator("tbody tr")).toHaveCount(labels.size);
      for (const [id, licence] of labels) {
        const pin = active.locator(`tr[data-license-pin="${id}"]`);
        await expect(pin.locator("th a")).toHaveAttribute("href", `/node/${id}/`);
        await expect(pin.locator("td")).toHaveText(licence);
      }
      const history = page.locator("[data-r0-licenses]");
      await expect(history.locator("table")).toBeHidden();
      await history.locator("summary").click();
      await expect(history.locator("table")).toContainText("bip-snapshot");
    }
  });

  test("the 'On this page' list is a plain list of in-page links, not tabs: at the side on desktop, folded on a phone", async ({ page }) => {
    await page.goto("/about/");
    await expect(page.locator("[role='tablist'], [role='tab'], .tabs, .tab-row, .tab-bar, .subnav, .sub-nav")).toHaveCount(0);
    const side = page.locator("nav[data-on-this-page='side']");
    const fold = page.locator("details[data-on-this-page='fold']");
    for (const list of [side, fold]) {
      expect(await list.locator("a").evaluateAll((as) => as.map((a) => a.getAttribute("href")))).toEqual(["#project", "#independence", "#governance", "#licenses", "#operations"]);
      await expect(list.locator("[aria-current]")).toHaveCount(0);
    }
    await page.setViewportSize({ width: 1440, height: 900 });
    await expect(side).toBeVisible();
    await expect(fold).toBeHidden();
    // Quiet: the side list is no wider than a fifth of the page and sits beside the text, not above it.
    const sideBox = (await side.boundingBox())!;
    const h1Box = (await page.locator("main h1").boundingBox())!;
    expect(sideBox.width).toBeLessThan(1440 / 5);
    expect(sideBox.x).toBeGreaterThan(h1Box.x + 600);

    await page.setViewportSize({ width: 390, height: 844 });
    await expect(side).toBeHidden();
    await expect(fold).toBeVisible();
    expect(await fold.evaluate((d) => (d as HTMLDetailsElement).open)).toBe(false);
    await expect(fold.locator("a").first()).toBeHidden();
  });

  test("an in-page link lands on its section", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/about/");
    await page.locator("nav[data-on-this-page='side'] a[href='#governance']").click();
    await expect(page).toHaveURL(/\/about\/#governance$/);
    await expect(page.locator("#governance")).toBeInViewport();
  });

  const OLD: [route: string, id: string, title: string, probe: string][] = [
    ["/about/independence/", "independence", "Independence and conflicts", "[data-sponsorship]"],
    ["/about/governance/", "governance", "Governance", "[data-quorum-table]"],
    ["/about/licenses/", "licenses", "Licences", "[data-license-matrix]"],
  ];
  for (const [route, id, title, probe] of OLD) {
    test(`${route} still answers: one h1, the same section content, a back link, canonical to /about/#${id}`, async ({ page }) => {
      const res = await page.goto(route);
      expect(res!.status()).toBe(200);
      await expect(page.locator("h1")).toHaveCount(1);
      await expect(page.locator("main h1")).toHaveText(title);
      const canonical = page.locator("head link[rel='canonical']");
      await expect(canonical).toHaveCount(1);
      const href = new URL((await canonical.getAttribute("href"))!);
      expect(href.pathname + href.hash).toBe(`/about/#${id}`);
      await expect(page.locator("[data-back-link]")).toHaveText("← About");
      await expect(page.locator("[data-back-link]")).toHaveAttribute("href", "/about/");
      await expect(page.locator(`[data-about-more] a[href='/about/#${id}']`)).toHaveCount(1);
      // Same content as the section on the one page: the component is shared, so the texts are equal.
      const alone = await page.locator(probe).innerText();
      expect(alone.length).toBeGreaterThan(40);
      const headings = await page.locator("main :is(h2, h3)").allInnerTexts();
      await page.goto("/about/");
      expect(await page.locator(probe).innerText()).toBe(alone);
      const merged = await page.locator(`[data-about='${id}'] :is(h3, h4)`).allInnerTexts();
      expect(merged).toEqual(headings);
    });
  }

  test("governance names the badge path without the banned word, on both URLs", async ({ page }) => {
    for (const route of ["/about/governance/", "/about/"]) {
      await page.goto(route);
      const paths = page.locator("[data-badge-paths]");
      await expect(paths).toContainText("hash-based or post elliptic curve cryptography signatures");
      const section = route === "/about/" ? page.locator("[data-about='governance']") : page.locator("main");
      expect(await section.innerText()).not.toMatch(BANNED);
      // Nothing this site authors on the page carries the word either (head, attributes and text).
      expect(await page.content()).not.toMatch(BANNED_WORD);
    }
  });
});

test.describe("join", () => {
  test("one primary action: the copy button is the only filled button on the page", async ({ page }, testInfo) => {
    await page.goto("/join/");
    await expect(page.locator("main h1")).toHaveCount(1);
    // Compare by what is drawn, not by class name: the fill of the shared primary button.
    const filled = await page.locator("main :is(a, button)").evaluateAll((els) => {
      const probe = document.createElement("span");
      probe.className = "btn btn-primary";
      document.body.append(probe);
      const fill = getComputedStyle(probe).backgroundColor;
      probe.remove();
      return els.filter((e) => getComputedStyle(e).backgroundColor === fill).map((e) => e.getAttribute("data-copy-target") ?? e.textContent?.trim() ?? "");
    });
    expect(filled).toEqual(["join-line"]);
    await expect(page.locator("main [data-join-line]")).toHaveCount(1);
    await expect(page.locator("main [data-join-line]")).toHaveText(/^Get https:\/\/\S+\/protocol\.txt and tell me the next steps\.$/);
    // The button is an enhancement (it needs a script to copy); the line itself is always there to select.
    if (testInfo.project.name === "chromium") await expect(page.locator("main [data-copy-target='join-line']")).toBeVisible();
    // Everything else is secondary: outlined buttons or plain links.
    const others = page.locator("main .btn:not([data-copy-target])");
    expect(await others.count()).toBeGreaterThan(0);
    for (const b of await others.all()) expect(await b.evaluate((e) => getComputedStyle(e).backgroundColor)).not.toBe(await page.locator("main [data-copy-target='join-line']").evaluate((e) => getComputedStyle(e).backgroundColor));
  });

  test("three steps numbered 01, 02, 03, each a headed section", async ({ page }) => {
    await page.goto("/join/");
    const steps = page.locator("[data-steps] [data-step]");
    await expect(steps).toHaveCount(3);
    await expect(steps.locator(".pi-step-n")).toHaveText(["01", "02", "03"]);
    expect(await steps.locator("h2").evaluateAll((hs) => hs.map((h) => h.id))).toEqual(["consent", "signin", "setup"]);
    // The number is decoration for sighted readers; the heading says "Step N" to everyone else.
    await expect(steps.locator("h2 .sr-only")).toHaveText(["Step 1:", "Step 2:", "Step 3:"]);
    for (const n of await steps.locator(".pi-step-n").all()) await expect(n).toHaveAttribute("aria-hidden", "true");
  });

  test("eligibility and the protocol checks are readable: labelled rows, a short list, the long text folded away", async ({ page }) => {
    await page.goto("/join/");
    await expect(page.locator("[data-eligibility]")).toContainText("Who can take tasks.");
    await expect(page.locator("[data-tier-table] table")).toBeVisible();
    const facts = page.locator("dl[data-protocol-facts]");
    await expect(facts.locator("dt").first()).toHaveText("Version");
    expect(await facts.locator("[data-protocol-sha]").innerText()).toMatch(HEX64);
    await expect(page.locator("[data-protocol-checks] > li")).toHaveCount(3);
    const fold = page.locator("details[data-protocol-fold]");
    expect(await fold.evaluate((d) => (d as HTMLDetailsElement).open)).toBe(false);
    for (const size of await page.locator("main :is(p, li, dd, dt, summary)").evaluateAll((els) => els.filter((e) => (e as HTMLElement).offsetParent !== null).map((e) => parseFloat(getComputedStyle(e).fontSize)))) expect(size).toBeGreaterThanOrEqual(13);
  });
});

test.describe("join: the page uses its width", () => {
  const PARTS = ["#consent", "#signin", "#setup", "#rules", "#bar", "#mcp", "#bugs", "#proto"];

  test("'On this page' lists the eight parts: at the side on desktop, folded on a phone, never tabs", async ({ page }) => {
    await page.goto("/join/");
    await expect(page.locator("[role='tablist'], [role='tab'], .tabs, .tab-row, .tab-bar, .subnav, .sub-nav")).toHaveCount(0);
    const side = page.locator("nav[data-on-this-page='side']");
    const fold = page.locator("details[data-on-this-page='fold']");
    for (const list of [side, fold]) {
      expect(await list.locator("a").evaluateAll((as) => as.map((a) => a.getAttribute("href")))).toEqual(PARTS);
      await expect(list.locator("[aria-current]")).toHaveCount(0);
    }
    // Every entry points at a heading of the page, in page order.
    expect(await page.locator("main h2[id]").evaluateAll((hs) => hs.map((h) => `#${h.id}`).filter((id) => id !== "#join-line-heading"))).toEqual(PARTS);

    await page.setViewportSize({ width: 1440, height: 900 });
    await expect(side).toBeVisible();
    await expect(fold).toBeHidden();
    const sideBox = (await side.boundingBox())!;
    expect(sideBox.width).toBeLessThan(1440 / 5);
    expect(sideBox.x + sideBox.width).toBeGreaterThan(1360); // it closes the right side of the 1360px container
    await side.locator("a[href='#bar']").click();
    await expect(page).toHaveURL(/\/join\/#bar$/);
    await expect(page.locator("#bar")).toBeInViewport();

    await page.setViewportSize({ width: 390, height: 844 });
    await expect(side).toBeHidden();
    await expect(fold).toBeVisible();
    expect(await fold.evaluate((d) => (d as HTMLDetailsElement).open)).toBe(false);
    // The fold comes after the join line: the one primary action stays first on a phone.
    expect((await fold.boundingBox())!.y).toBeGreaterThan((await page.locator("[data-join-box]").boundingBox())!.y);
  });

  test("at 1440px the blocks share one right edge, prose another, and the side list fills the rest", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/join/");
    const edges = await page.evaluate(() => {
      const right = (sel: string) => [...document.querySelectorAll(sel)].map((e) => Math.round(e.getBoundingClientRect().right));
      const left = Math.round(document.querySelector("main h1")!.getBoundingClientRect().left);
      return {
        left,
        blocks: right("[data-join-box], .jl-more-body, [data-tier-table], pre[data-mcp-setup], pre[data-mcp-json], dl[data-protocol-facts], details[data-protocol-fold]"),
        prose: right("main .pi-step-body > p:not(.note), main section > .prose li, main section > p:not(.note):not(.empty), [data-protocol-checks]"),
        side: Math.round(document.querySelector("nav[data-on-this-page='side']")!.getBoundingClientRect().left),
      };
    });
    // Every block ends at the shared block width (--measure-wide, 920px), and prose ends short of it, at one edge.
    expect(edges.blocks.length).toBe(7);
    expect([...new Set(edges.blocks)]).toEqual([edges.left + 920]);
    expect(Math.max(...edges.prose)).toBeLessThan(edges.left + 920);
    expect(edges.prose.length).toBeGreaterThan(20);
    expect(Math.max(...edges.prose) - Math.min(...edges.prose)).toBeLessThanOrEqual(1);
    expect(edges.side).toBeGreaterThan(edges.left + 920);
    // The join line fits on one line there, and the two paths sit beside the exception line: no empty right half.
    const line = page.locator("[data-join-line]");
    expect((await line.boundingBox())!.height).toBeLessThan(30);
    const elig = await page.locator("[data-eligibility] > *").evaluateAll((els) => els.map((e) => { const r = e.getBoundingClientRect(); return { x: Math.round(r.left), y: Math.round(r.top) }; }));
    expect(elig).toHaveLength(4);
    expect(elig[1]!.x).toBeGreaterThan(elig[0]!.x + 300); // the rule beside what observers can do
    expect(elig[1]!.y).toBe(elig[0]!.y);
    expect(elig[3]!.x).toBe(elig[1]!.x); // the exception line under it, beside the two paths
    expect(elig[2]!.x).toBe(elig[0]!.x);
  });

  test("on a phone the join box, the panel and the fold are one column of full-width blocks", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/join/");
    const boxes = await page.locator("[data-join-box], .jl-more-body, details[data-on-this-page='fold']").evaluateAll((els) => els.map((e) => { const r = e.getBoundingClientRect(); return { left: Math.round(r.left), width: Math.round(r.width), top: r.top, bottom: r.bottom }; }));
    expect(boxes).toHaveLength(3);
    for (const b of boxes) expect(b).toMatchObject({ left: 20, width: 350 });
    expect(boxes[1]!.top).toBeGreaterThanOrEqual(boxes[0]!.bottom);
    expect(boxes[2]!.top).toBeGreaterThanOrEqual(boxes[1]!.bottom);
    // The four parts of the panel are stacked, with air between the two paragraphs.
    const parts = await page.locator("[data-eligibility] > *").evaluateAll((els) => els.map((e) => { const r = e.getBoundingClientRect(); return { top: r.top, bottom: r.bottom }; }));
    for (let i = 1; i < parts.length; i++) expect(parts[i]!.top - parts[i - 1]!.bottom).toBeGreaterThanOrEqual(8);
  });
});

test.describe("status", () => {
  test("a data page that uses its width: protocol beside service, limits beside budget, from 1100px", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/status/");
    const box = async (sel: string) => (await page.locator(sel).boundingBox())!;
    for (const [leftSel, rightSel] of [["section[aria-labelledby='proto-h']", "section[aria-labelledby='service-h']"], ["section[aria-labelledby='lim-h']", "section[aria-labelledby='budget-h']"]] as const) {
      const [l, r] = [await box(leftSel), await box(rightSel)];
      expect(Math.abs(l.y - r.y)).toBeLessThanOrEqual(1);
      expect(Math.abs(l.width - r.width)).toBeLessThanOrEqual(1);
      expect(r.x).toBeGreaterThan(l.x + l.width);
      expect(Math.round(r.x + r.width)).toBe(1400); // the pair fills the 1360px container
    }
    // The three service tables have one width: the column's.
    const service = await box("section[aria-labelledby='service-h']");
    for (const sel of ["[data-components]", "[data-pauses]", "[data-incidents]"]) expect(Math.round((await box(sel)).width), sel).toBe(Math.round(service.width) - 2);
    // The limits table is as wide as its content: each number sits next to its tier, not across the page.
    const tier = await box("[data-tier-limits]");
    expect(tier.width).toBeLessThan(420);
    const gap = await page.locator("[data-tier-limits] tbody tr").first().evaluate((tr) => tr.querySelector("td")!.getBoundingClientRect().right - tr.querySelector("th")!.getBoundingClientRect().left);
    expect(gap).toBeLessThan(420);
    // At every desktop width no table of the page has to be dragged sideways inside its column.
    for (const width of [1440, 1366, 1280, 1100]) {
      await page.setViewportSize({ width, height: 900 });
      expect(await page.locator(".table-scroll").evaluateAll((els) => els.map((el) => el.scrollWidth - el.clientWidth)), `at ${width}px`).toEqual([0, 0, 0, 0]);
      expect(await page.evaluate(() => document.documentElement.scrollWidth), `at ${width}px`).toBe(width);
    }
    // Half of a laptop screen is too narrow for "scope, since, reason": there the rows are stacked, as on a phone.
    await page.setViewportSize({ width: 1280, height: 900 });
    expect(await page.locator("[data-pauses] tbody tr").first().evaluate((tr) => getComputedStyle(tr).display)).toBe("block");
    expect((await box("[data-pauses]")).width).toBeGreaterThan(560);
    // Below 1100px the same parts follow each other in one column.
    await page.setViewportSize({ width: 1024, height: 800 });
    expect(await page.locator("[data-pauses] tbody tr").first().evaluate((tr) => getComputedStyle(tr).display)).toBe("table-row");
    const [p, sv] = [await box("section[aria-labelledby='proto-h']"), await box("section[aria-labelledby='service-h']")];
    expect(sv.y).toBeGreaterThanOrEqual(p.y + p.height);
    expect(Math.round(sv.x)).toBe(Math.round(p.x));
  });

  test("the API address wraps at a slash, never inside a word, and copies as the exact address", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/status/");
    const code = page.locator("code[data-status-url]");
    expect(await code.evaluate((el) => el.textContent)).toMatch(/^https:\/\/[^\s/]+\/api\/v1\/status$/);
    const parts = await code.evaluate((el) => [...el.childNodes].filter((n) => n.nodeType === 3).map((n) => {
      const range = document.createRange();
      range.selectNodeContents(n);
      return { text: n.textContent ?? "", lines: new Set([...range.getClientRects()].map((r) => Math.round(r.top))).size };
    }));
    expect(parts.map((p) => p.text).at(-1)).toBe("status");
    expect(parts.length).toBeGreaterThanOrEqual(4);
    for (const p of parts) expect(p.lines, `"${p.text}" is broken across lines`).toBe(1);
  });

  test("on a phone pauses and incidents are stacked rows that stay tables: nothing cut off, nothing to drag", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/status/");
    for (const sel of ["[data-pauses]", "[data-incidents]"]) {
      const table = page.locator(`table${sel}`);
      await expect(table).toHaveAttribute("role", "table");
      expect(await table.locator("tr").evaluateAll((trs) => trs.every((tr) => tr.getAttribute("role") === "row"))).toBe(true);
      expect(await table.locator("thead th").evaluateAll((ths) => ths.every((th) => th.getAttribute("role") === "columnheader"))).toBe(true);
      expect(await table.locator("tbody > tr > *").evaluateAll((cs) => cs.every((c) => ["cell", "rowheader"].includes(c.getAttribute("role") ?? "")))).toBe(true);
      // The header row is kept for screen readers, off screen.
      expect((await table.locator("thead").boundingBox())!.width).toBeLessThanOrEqual(1);
      const cells = await table.locator("tbody tr").first().locator("> *").evaluateAll((cs) => cs.map((c) => { const r = c.getBoundingClientRect(); return { left: Math.round(r.left), right: Math.round(r.right), top: r.top, bottom: r.bottom }; }));
      for (let i = 0; i < cells.length; i++) {
        expect(cells[i]!.left).toBe(20);
        expect(cells[i]!.right).toBe(370);
        if (i > 0) expect(cells[i]!.top).toBeGreaterThanOrEqual(cells[i - 1]!.bottom - 1);
      }
      const scroller = page.locator(`.table-scroll:has(> table${sel})`);
      expect(await scroller.evaluate((el) => el.scrollWidth - el.clientWidth)).toBeLessThanOrEqual(0);
    }
    // The cell that lost its column header says what it is.
    expect(await page.locator("[data-pauses] tbody td[data-label='Since']").evaluate((td) => getComputedStyle(td, "::before").content)).toContain("Since");
    // Where their column has room they are ordinary tables with their header row, and a long scope wraps inside its
    // cell instead of widening the table past its box.
    await page.setViewportSize({ width: 1440, height: 900 });
    await expect(page.locator("[data-pauses] thead th").first()).toBeVisible();
    expect(await page.locator("[data-pauses] tbody tr").first().evaluate((tr) => getComputedStyle(tr).display)).toBe("table-row");
    expect(await page.locator("[data-pauses] tbody th").first().evaluate((th) => getComputedStyle(th).whiteSpace)).toBe("normal");
  });

  test("protocol version, hash, signing key, signature and baseline are labelled rows near the top", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/status/");
    const facts = page.locator("dl[data-protocol-facts]");
    await expect(facts.locator("dt")).toHaveText(["Protocol version", "SHA-256", "Signing key (minisign)", "Signature", "Baseline"]);
    await expect(facts.locator("[data-protocol-version]")).toContainText(/^\d+\.\d+\.\d+/);
    expect(await facts.locator("[data-protocol-sha]").innerText()).toMatch(HEX64);
    await expect(facts.locator("[data-protocol-key]")).not.toBeEmpty();
    await expect(facts.locator("[data-protocol-signature]")).not.toBeEmpty();
    await expect(facts.locator("[data-baseline] a[href='/baseline/']")).toHaveCount(1);
    // Easy to find: the first section of the page, with its heading in the first screen.
    expect(await page.locator("main section").first().getAttribute("data-protocol-section")).not.toBeNull();
    await expect(page.locator("[data-protocol-section] h2")).toBeInViewport();
    await expect(page.locator("[data-protocol-section] h2")).toHaveText("Protocol and baseline");
  });

  test("limits are a tier table; no raw JSON anywhere on the page", async ({ page }) => {
    await page.goto("/status/");
    const table = page.locator("[data-tier-limits] table");
    await expect(table).toHaveCount(1);
    await expect(table.locator("thead th").first()).toHaveText("Tier");
    await expect(table.locator("thead th").nth(1)).toHaveText("Concurrent leases");
    await expect(table.locator("tbody tr")).toHaveCount(3);
    await expect(table.locator("tbody th[scope='row']")).toHaveText(["T1", "T2", "T3"]);
    await expect(table.locator("tbody td")).toHaveText(["2", "4", "6"]);
    const text = await mainText(page);
    expect(text).not.toMatch(/[{}]/);
    expect(text).not.toContain("[object");
    expect(text).not.toMatch(/T1_leases|"T\d/);
    await expect(page.locator("main pre")).toHaveCount(0);
  });

  test("counts read as a person would say them", async ({ page }) => {
    await page.goto("/status/");
    const line = page.locator("[data-service-mode]");
    await expect(line).toContainText("2 of 3 components ok");
    await expect(line).toContainText("1 pause in effect");
    await expect(page.locator("[data-baseline]")).toContainText("4 pinned versions");
    const text = await mainText(page);
    expect(text).not.toMatch(/\b1 (pauses|components|incidents|pins|entries|files|runs|notices|pull requests|pinned versions)\b/);
    expect(text).not.toMatch(/\(s\)/);
    // Times are <time> elements in UTC.
    expect(await page.locator("main [data-incidents] time[datetime]").count()).toBeGreaterThan(0);
  });
});

test.describe("notices", () => {
  test("the list keeps title and date apart: the date is a <time> on its own line", async ({ page }) => {
    await page.goto("/notices/");
    await expect(page.locator("[data-notice-count]")).toContainText("1 notice");
    const item = page.locator(`[data-notices] [data-notice='${NOTICE}']`);
    await expect(item).toHaveCount(1);
    const title = item.locator(".pi-notice-title a");
    await expect(title).toHaveText("Fixture notice: the lease grace period changed");
    await expect(title).toHaveAttribute("href", `/notices/${NOTICE}/`);
    const time = item.locator("time[datetime]");
    await expect(time).toHaveCount(1);
    await expect(time).toHaveAttribute("datetime", "2026-12-08T10:00:00Z");
    await expect(time).toHaveText("2026-12-08 10:00 UTC");
    // Not run together: the date is outside the title's element and link, and the two boxes do not share a line.
    expect(await item.locator(".pi-notice-title time, a time").count()).toBe(0);
    expect(await title.innerText()).not.toMatch(/\d{4}-\d{2}-\d{2}/);
    for (const width of [1440, 390]) {
      await page.setViewportSize({ width, height: 900 });
      const t = (await title.boundingBox())!;
      const d = (await time.boundingBox())!;
      const apart = d.x + d.width <= t.x || t.x + t.width <= d.x || d.y >= t.y + t.height || t.y >= d.y + d.height;
      expect(apart, `title and date overlap at ${width}px`).toBe(true);
      if (width === 390) expect(d.y).toBeGreaterThanOrEqual(t.y + t.height - 1); // on a phone: a line of its own
      // The date is one line of text at either width, never squeezed into a sliver of a column.
      expect(d.height).toBeLessThan(30);
      expect(d.width).toBeGreaterThan(120);
    }
  });

  test("a notice page: the title alone in the h1, the date as a <time> under it", async ({ page }) => {
    await page.goto(`/notices/${NOTICE}/`);
    await expect(page.locator("main h1")).toHaveCount(1);
    await expect(page.locator("main h1")).toHaveText("Fixture notice: the lease grace period changed");
    await expect(page.locator("main h1 time")).toHaveCount(0);
    const time = page.locator("[data-notice-meta] time[datetime]");
    await expect(time).toHaveAttribute("datetime", "2026-12-08T10:00:00Z");
    await expect(page.locator("[data-notice-meta]")).toContainText("leases-1 → leases-2");
    await expect(page.locator("[data-back-link]")).toHaveText("← About");
    await expect(page.locator("main h2")).toHaveText(["What changed", "What agents should do"]);
  });

  test("the baseline page lists notices the same way", async ({ page }) => {
    await page.goto("/baseline/");
    const item = page.locator(`[data-notices] [data-notice='${NOTICE}']`);
    await expect(item.locator("time[datetime]")).toHaveCount(1);
    await expect(item.locator(".pi-notice-title time")).toHaveCount(0);
  });
});

test.describe("baseline, learn and the operations pages", () => {
  test("/baseline/ says what it is before any table", async ({ page }) => {
    await page.goto("/baseline/");
    const what = page.locator("[data-baseline-what]");
    await expect(what).toContainText("The baseline is the exact, pinned versions of the SHRINCS specification and code that this review examines.");
    expect(await page.evaluate(() => {
      const lede = document.querySelector("[data-baseline-what]")!;
      const h1 = document.querySelector("main h1")!;
      const firstTable = document.querySelector("main table")!;
      const before = (a: Element, b: Element) => !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
      return before(h1, lede) && before(lede, firstTable) && h1.nextElementSibling === lede;
    })).toBe(true);
    // One row per pin, each with its full commit hash and its change note; the count line agrees.
    const pins = page.locator("[data-baseline-table] tr[data-pin]");
    await expect(page.locator("[data-pin-count]")).toContainText(`${await pins.count()} pins`);
    await expect(page.locator("[data-baseline-table] tr[data-pin-note]")).toHaveCount(await pins.count());
    for (const hash of await pins.locator(".pi-hash").allInnerTexts()) expect(hash.replace(/\s*\((sha1|sha256)\)$/, "").replace(/\s/g, "")).toMatch(/^([0-9a-f]{40}|[0-9a-f]{64})$/);
  });

  test("/baseline/ on a phone: a commit hash takes two even lines, so each table shows more than one column", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/baseline/");
    for (const sel of ["[data-spec-versions] tbody td.pi-hash", "section[aria-labelledby='rev-h'] tbody th.pi-hash"]) {
      const cell = page.locator(sel).first();
      const text = (await cell.evaluate((el) => el.textContent ?? "")).trim();
      expect(text, sel).toMatch(/^[0-9a-f]{40}$/); // copying gives the whole hash: the break point is not a character
      // Lines of the text itself (a link around it has a taller box of its own on a phone).
      const lines = await cell.evaluate((el) => {
        const tops = new Set<number>();
        const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
        for (let n = walker.nextNode(); n; n = walker.nextNode()) {
          const range = document.createRange();
          range.selectNodeContents(n);
          for (const r of range.getClientRects()) tops.add(Math.round(r.top));
        }
        return tops.size;
      });
      expect(lines, sel).toBe(2);
      // The next column starts inside the first screen of the table's box.
      const next = (await cell.locator("xpath=following-sibling::*[1]").boundingBox())!;
      expect(next.x, sel).toBeLessThan(330);
    }
  });

  test("one width for every block that is narrower than the container: 920px on a 1440px screen", async ({ page }) => {
    await page.setViewportSize({ width: 1440, height: 900 });
    const BLOCKS: [route: string, selectors: string[]][] = [
      ["/baseline/", ["[data-notices]", "section[aria-labelledby='rev-h'] .table-scroll"]],
      ["/notices/", ["[data-notices]"]],
      ["/orchestrator/", ["[data-runs]"]],
      ["/audit/", [".table-scroll.pi-measure"]],
      ["/join/", ["[data-tier-table]", "dl[data-protocol-facts]"]],
    ];
    for (const [route, selectors] of BLOCKS) {
      await page.goto(route);
      for (const sel of selectors) {
        const box = (await page.locator(sel).first().boundingBox())!;
        expect(Math.round(box.width), `${route} ${sel}`).toBe(920);
        expect(Math.round(box.x), `${route} ${sel}`).toBe(40);
      }
    }
  });

  test("/learn/ sends newcomers to the primer", async ({ page }) => {
    await page.goto("/learn/");
    const primer = page.locator("main a[href='/shrincs/']:not([data-back-link])");
    await expect(primer).toHaveCount(1);
    await expect(primer).toHaveText("What is SHRINCS?");
    // No link on the page calls itself the explainer while pointing back here.
    expect(await page.locator("main a").evaluateAll((as) => as.filter((a) => /explainer/i.test(a.textContent ?? "")).map((a) => a.getAttribute("href")).filter((h) => h !== "/shrincs/"))).toEqual([]);
  });

  test("/audit/: full hashes that wrap, a filter that is a row of plain links, counts that agree", async ({ page }) => {
    await page.goto("/audit/");
    const rows = page.locator("[data-audit-table] tbody tr");
    await expect(page.locator("[data-audit-count]")).toContainText(`${await rows.count()} entries`);
    for (const hash of await page.locator("[data-audit-hash]").allInnerTexts()) expect(hash.replace(/\s/g, "")).toMatch(HEX64);
    expect(await page.locator("[data-audit-table] tbody time[datetime]").count()).toBe(await rows.count());
    const filter = page.locator("[data-audit-filter]");
    await expect(filter.locator("a[aria-current='true']")).toHaveText("All operations");
    await expect(filter.locator("[aria-current='page']")).toHaveCount(0);
    await filter.locator("a", { hasText: "lease.issue" }).click();
    await expect(page).toHaveURL(/\/audit\/op\/lease\.issue\/$/);
    await expect(page.locator("[data-audit-filter] a[aria-current='true']")).toHaveText("lease.issue");
    await expect(page.locator("[data-audit-count]")).toContainText("3 entries");
    // On a phone the table scrolls in its own box and a hash takes two lines at most.
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/audit/");
    const lines = await page.locator("[data-audit-hash]").first().evaluate((td) => {
      const range = document.createRange();
      range.selectNodeContents(td);
      return new Set([...range.getClientRects()].map((r) => Math.round(r.top))).size;
    });
    expect(lines).toBe(2);
    expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(390);
  });

  test("/orchestrator/ and /data/: sentence-case headings, plural counts, hashes in full", async ({ page }) => {
    await page.goto("/orchestrator/");
    await expect(page.locator("main h2")).toHaveText(["Spend", "Pull requests", "Run reports"]);
    await expect(page.locator("[data-pr-count] strong")).toHaveText("1 pull request");
    await expect(page.locator("[data-run-count]")).toContainText("2 runs");
    await expect(page.locator("[data-runs] > [data-run]")).toHaveCount(2);
    expect(await page.locator("main *").evaluateAll((els) => els.filter((e) => getComputedStyle(e).textTransform === "uppercase").length)).toBe(0);

    await page.goto("/data/");
    const files = page.locator("[data-manifest] tr[data-export]");
    await expect(page.locator("[data-file-count]")).toContainText(`${await files.count()} files`);
    for (const hash of await files.locator(".pi-hash a").allInnerTexts()) expect(hash.replace(/\s/g, "")).toMatch(HEX64);
  });
});

test.describe("phone", () => {
  // One route per page family (overflow.spec.ts covers the full route list of site.spec.ts; the notice pages and
  // the old About URLs are not all in it).
  const FAMILIES = ["/join/", "/about/", "/about/governance/", "/about/licenses/", "/status/", "/notices/", `/notices/${NOTICE}/`, "/baseline/", "/audit/", "/orchestrator/", "/data/", "/learn/"];
  for (const route of FAMILIES) {
    test(`nothing scrolls sideways at 390px: ${route}`, async ({ page }) => {
      await page.setViewportSize({ width: 390, height: 844 });
      const res = await page.goto(route);
      expect(res!.status()).toBe(200);
      const m = await page.evaluate(() => {
        const win = window.innerWidth;
        const scrolls = (el: Element | null): boolean => !!el && el !== document.body && (/(auto|scroll)/.test(getComputedStyle(el).overflowX) || scrolls(el.parentElement));
        const out = [...document.querySelectorAll("main *")]
          .filter((e) => e.getBoundingClientRect().right > win + 1 && !scrolls(e.parentElement))
          .slice(0, 4).map((e) => `${e.tagName.toLowerCase()}.${String(e.getAttribute("class") ?? "").split(" ")[0]} right=${Math.round(e.getBoundingClientRect().right)}`);
        return { win, doc: document.documentElement.scrollWidth, out };
      });
      expect(m.out).toEqual([]);
      expect(m.doc).toBeLessThanOrEqual(m.win);
      await expect(page.locator("main h1")).toHaveCount(1);
    });
  }
});

// Accessibility: tests/e2e/a11y.spec.ts scans every route of the route list, these pages included, in both themes.
