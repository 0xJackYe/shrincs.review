import { expect, test, type Locator } from "@playwright/test";

// What each figure of the "What is SHRINCS?" primer states: the exact digits, offsets, sizes and labels, figure by
// figure. Ported from the four specs of the figure demo pages (shrincs-figs-c, shrincs-p2-b, p2-c, shrincs-p2-d),
// which were removed with those pages, and pointed at /shrincs/, where the figures now live. Every number here was
// checked against the pinned specification; the tests keep the page from drifting away from it. Reference tables sit
// in closed folds under the drawings, so most assertions read text content, which a closed fold still holds.
// Layout, the step controls and accessibility are in shrincs.spec.ts and steps.spec.ts.
const ROUTE = "/shrincs/";
const texts = (l: Locator) => l.evaluateAll((els) => els.map((e) => (e.textContent ?? "").replace(/\s+/g, " ").trim()));
const titles = (fig: Locator) => texts(fig.locator(".steps-list > li .steps-title"));
const has = async (fig: Locator, strings: (string | RegExp)[]) => { for (const s of strings) await expect(fig).toContainText(s); };

test.beforeEach(async ({ page }) => { await page.goto(ROUTE); });

test("anatomy and the two families at work: three procedures; a 64-byte signature beside four revealed values", async ({ page }) => {
  await has(page.locator("#fig-anatomy"), ["key", "sign", "verif"]);
  const fig = page.locator("#fig-ecc-steps");
  expect(await titles(fig)).toEqual(["Make the key", "Sign", "What travels", "Verify", "The one-way step"]);
  await has(fig, ["P = d·G", "R = k·G", "s = k + e·d", "s·G − e·P", "the signature: 64 bytes", "32 bytes", "digits 3 1 0 2", "514 bytes"]);
  // Two lanes in every step: elliptic curve first, hash-based second.
  await expect(fig.locator(".fes-lane")).toHaveCount(2);
  const lanes = await texts(fig.locator(".fes-who"));
  expect(lanes.length).toBeGreaterThanOrEqual(8);
  expect(lanes.filter((l) => l === "Elliptic curve").length).toBe(lanes.length / 2);
  expect(lanes.filter((l) => l === "Hash-based").length).toBe(lanes.length / 2);
});

test("the comparison states both families' sizes and costs, and draws the sizes to scale", async ({ page }) => {
  const fig = page.locator("#fig-ecc-vs-hash");
  await has(fig, ["secp256k1", "SHA-256", "32 bytes", "33 bytes", "48 bytes", "82 bytes", "64 bytes", "72 bytes", "548 to 5,777 bytes", "4,619",
    "309,054", "547,649,022", "16,510", "547,356,475", "1,707,229", "127 SHA-256", "255 to 2,792", "709,632", "NIST security category 1",
    "SHRINCSNET, one prototype", "No limit is defined"]);
  // Thirteen rows, each a headline of its own and at most ten words under it; the full sentences are folded away.
  const rows = fig.locator(".fev-row");
  await expect(rows).toHaveCount(13);
  expect(await texts(rows.locator(".fev-k"))).toEqual(["Built from", "Secret key", "Public key", "Signature", "To make a key", "To sign", "To verify", "Security rests on",
    "Must never repeat", "Signatures per key", "Combining and deriving keys", "Security target", "In Bitcoin"]);
  const few = await texts(fig.locator(".fev-row .fev-t"));
  expect(few).toHaveLength(26);
  for (const f of few) expect(f.split(/\s+/).length, f).toBeLessThanOrEqual(10);
  await expect(fig.locator("details.fev-more .fev-full-row")).toHaveCount(13);
  // The two strips: every bar is as wide as its bytes, on its strip's own scale.
  await expect(fig.locator(".fev-strip")).toHaveCount(2);
  for (const [i, full, bytes] of [[0, 48, [32, 33, 48]], [1, 5777, [64, 72, 548, 4619, 5777]]] as const) {
    const bars = await fig.locator(".fev-strip").nth(i).locator("svg.fev-bar-g").evaluateAll((svgs) => svgs.map((s) => ({ box: s.getAttribute("viewBox"), w: Number(s.querySelector(".fev-bar-fill")?.getAttribute("width")) })));
    expect(bars.map((b) => b.w), `strip ${i}`).toEqual([...bytes]);
    for (const b of bars) expect(b.box, `strip ${i}`).toBe(`0 0 ${full} 10`);
    await expect(fig.locator(".fev-strip").nth(i).locator(".fev-scale")).toContainText(`full width = ${full.toLocaleString("en-US")} bytes`);
  }
  // One colour rule for size bars: elliptic curve an ink outline, stateful filled, stateless an accent outline.
  expect(await fig.locator(".fev-strip").nth(1).locator(".fev-bar").evaluateAll((ls) => ls.map((l) => /fev-bar--(\w+)/.exec(l.className)?.[1]))).toEqual(["ec", "ec", "sf", "sf", "sl"]);
});

test("the chain figure draws the specification's example: digits 3 1 0 2, one revealed value per chain, and the search for a counter", async ({ page }) => {
  const fig = page.locator("#fig-chain-steps");
  await expect(fig).toHaveAttribute("data-steps-count", "9");
  expect((await titles(fig)).at(-1)).toBe("Search for a counter that fits");
  // Four chains of four values: sixteen squares; the four revealed ones carry the digits, at rows 3, 1, 0 and 2.
  const squares = fig.locator(".chg--chains .chg-c");
  await expect(squares).toHaveCount(16);
  expect((await texts(fig.locator(".chg--chains .fa-node--key"))).sort()).toEqual(["0", "1", "2", "3"]);
  await has(fig, ["3", "accepted", "rejected", "used", "Example tries. In this drawing 44 of the 256 sets of digits total 6.",
    "4 chains and digits 0 to 3", "32 chains and digits 0 to 15, with a total of 240"]);
  // The tries: two counters whose digits do not total 6, then the one that does, with the example's digits.
  expect(await texts(fig.locator(".chg-tl.chg-try .chg-long"))).toEqual(["counter 0", "counter 1", "counter 2"]);
  const tried = await texts(fig.locator(".chg-v.chg-try:not(.chg-vt)"));
  expect([tried.slice(0, 4), tried.slice(4, 8), tried.slice(8, 12)]).toEqual([["2", "3", "1", "1"], ["1", "0", "2", "1"], ["3", "1", "0", "2"]]);
  expect(await texts(fig.locator(".chg-vt.chg-try"))).toEqual(["7", "4", "6"]);
  // Only the third try, the first whose digits total 6, is marked as the one used.
  expect(await fig.locator(".chg-tl.chg-try").evaluateAll((els) => els.map((el) => el.classList.contains("is-hit")))).toEqual([false, false, true]);
  // At full size: the specification's numbers for the stateful path's one-time key.
  await has(fig.locator("details.fx-more"), ["32", "240", "514 bytes", "65,536", "smallest counter"]);
});

test("the reuse figure: two signatures, the pooled squares, a third message with the same total, and the counts", async ({ page }) => {
  const fig = page.locator("#fig-reuse");
  await expect(fig).toHaveAttribute("data-steps-count", "6");
  const squares = fig.locator(".chg--chains .chg-c");
  await expect(squares).toHaveCount(16);
  // Four values revealed by each signature, none shared.
  const marks = (await squares.evaluateAll((els) => els.map((e) => [...e.querySelectorAll(".fa-node--key")].map((k) => k.textContent).join("+")))).filter(Boolean);
  expect(marks.filter((m) => m === "1st")).toHaveLength(4);
  expect(marks.filter((m) => m === "2nd")).toHaveLength(4);
  // The table: three messages with one total; the lowest revealed rows; where each starting value came from.
  const sum = (xs: string[]) => xs.reduce((s, x) => s + Number(x), 0);
  const v = await texts(fig.locator(".chg-v:not(.chg-vt)"));
  const rows = [0, 1, 2, 3, 4, 5].map((i) => v.slice(4 * i, 4 * i + 4));
  expect(rows[0]).toEqual(["3", "1", "0", "2"]);
  expect(rows[1]).toEqual(["0", "3", "3", "0"]);
  expect([sum(rows[0]!), sum(rows[1]!), sum(rows[3]!)]).toEqual([6, 6, 6]);
  expect(rows[2]).toEqual(rows[0]!.map((a, c) => String(Math.min(Number(a), Number(rows[1]![c])))));
  expect(rows[4]).toEqual(rows[3]!.map((t, c) => String(Number(t) - Number(rows[2]![c]))));
  expect(rows[5]).toEqual(["2nd", "1st", "1st", "2nd"]);
  expect(await texts(fig.locator(".chg-vt"))).toEqual(["6", "6", "6"]);
  await has(fig, ["44 sets of digits add up to 6", "32 of the other 42 can be forged; from one signature, none", "Counted for this drawing"]);
  // The forgery is not drawn as a passed check: no green anywhere in this figure.
  await expect(fig.locator(".fa-node--ok, .fig-sw--ok, .chg-eq")).toHaveCount(0);
});

test("the checksum figure: six chains, the checksum written 1 2, and 1 1 once a message digit is raised", async ({ page }) => {
  const fig = page.locator("#fig-checksum");
  await has(fig, ["message 3 + 1 + 0 + 2 = 6; checksum 12 − 6 = 6, written 1 2", "message 3 + 2 + 0 + 2 = 7; checksum 12 − 7 = 5, written 1 1",
    "4 message chains and 2 checksum chains", "32 and 3, 35 chains in all", "a hash does not run backwards"]);
  expect(await texts(fig.locator(".chk-grid").first().locator(".chk-d"))).toEqual(["3", "1", "0", "2", "1", "2"]);
  expect(await texts(fig.locator(".chk-grid").nth(1).locator(".chk-d"))).toEqual(["3", "2", "0", "2", "1", "1"]);
  await expect(fig.locator("[data-steps-controls]")).toHaveCount(0);
});

test("the Merkle figure: eight leaves, three sibling hashes, one comparison with the root", async ({ page }) => {
  const fig = page.locator("#fig-merkle-steps");
  expect(await titles(fig)).toEqual(["Recompute the leaf", "Read the sibling hashes", "Hash with sibling 1", "Hash with sibling 2", "Hash with sibling 3", "Compare with the public key"]);
  await has(fig, ["8 of the tree's 15 nodes were never sent or computed", "sf_root", "16 bytes", "accepted", "a balanced tree of depth 3: 8 leaves, 3 sibling hashes, 48 bytes",
    "255 levels deep, with 256 leaves"]);
});

test("the two paths: state, size, limit and first byte for each, the verifier's one check, and four sizes to scale", async ({ page }) => {
  const fig = page.locator("#fig-two-paths");
  await has(fig, ["548 bytes", "16 or 17 bytes more for each signature in this shape, except the last, which is the same size as the one before it", "Never more than 4,619", "5,777 bytes", "about 1.1 trillion", "A hard count", "A security bound",
    "The leaf's height, 0 to 254", "660 bytes at depth 8, 854 at depth 20, computed", "typically 256 (depth 8, the same as an unbalanced tree of depth 255) to about 1 million (depth 20)",
    "depth 5, 6 one-time keys", "reads the first byte, recomputes sf_root or sl_root", "about 10.54 times smaller"]);
  expect(await texts(fig.locator(".fbp-fact > .fb-label"))).toEqual(["State", "Size", "Limit", "First byte", "State", "Size", "Limit", "First byte"]);
  expect((await texts(fig.locator(".fbp-fact"))).at(-1)).toBe("First byte255.");
  // The size rows: 548, 1,563 (no "about": it follows from the layout), 4,619 and 5,777, each bar as wide as its bytes.
  expect(await texts(fig.locator(".fbp-row-v"))).toEqual(["548", "1,563", "4,619", "5,777"]);
  await expect(fig).not.toContainText("about 1,563");
  const bars = await fig.locator("svg.fbp-bar").evaluateAll((svgs) => svgs.map((s) => ({ box: s.getAttribute("viewBox"), w: Number(s.querySelector(".fbp-bar-fill")?.getAttribute("width")), kind: s.getAttribute("class") })));
  expect(bars.map((b) => b.w)).toEqual([548, 1563, 4619, 5777]);
  for (const b of bars) expect(b.box).toBe("0 0 5777 10");
  // One colour rule for size bars: stateful filled, stateless outlined.
  expect(bars.map((b) => /fbp-bar--sl/.test(b.kind ?? ""))).toEqual([false, false, false, true]);
  // The trees are pictures with a text alternative; the facts under them are real text.
  await expect(fig.locator("svg[role='img']")).toHaveCount(2);
  await expect(fig.locator("[role='img'] .fbp-fact")).toHaveCount(0);
});

test("the seed and the keys: 48 random bytes, 32 chains of 15 hashes, two roots, a 48-byte and an 82-byte key", async ({ page }) => {
  const seed = page.locator("#fig-seed-derive");
  await expect(seed).toHaveAttribute("data-steps-count", "7");
  await has(seed, ["48 random bytes", "2 structure bytes", "sk_seed", "sk_prf", "pk_seed", "32 chains", "15 hashes long", "256 leaves", "512 leaves", "35 chains",
    "Public key48 bytes", "Secret key82 bytes", "Starts at 0, kept by the signer outside the key", "425,982", "547,649,022"]);
  // Byte offsets of the two layouts.
  expect(await texts(seed.locator(".fsd-key").first().locator(".fsd-off"))).toEqual(["0", "16", "32", "48"]);
  expect(await texts(seed.locator(".fsd-key").nth(1).locator(".fsd-off"))).toEqual(["0", "16", "32", "48", "64", "66", "82"]);
  const keys = page.locator("#fig-keys");
  await has(keys, ["48 bytes", "82 bytes", "pk_seed", "sl_root", "sf_root", "sk_seed", "sk_prf"]);
});

test("the stateful walk: seven steps, five sizes to scale, the leaves in counter order", async ({ page }) => {
  const fig = page.locator("#fig-stateful-walk");
  await expect(fig).toHaveAttribute("data-steps-count", "7");
  await expect(fig.locator(".fsw-bar .fsw-bar-l")).toHaveText(["Counter 0", "Counter 1", "Counter 2", "Counter 254", "Counter 255"]);
  await expect(fig.locator(".fsw-bar .fsw-bar-v b")).toHaveText(["548", "564", "580", "4,619", "4,619"]);
  // Every bar is drawn in a box 4,619 units wide, its three parts at their byte counts, end to end.
  const bars = await fig.locator("svg.fsw-bar-g").evaluateAll((svgs) => svgs.map((s) => {
    const w = (c: string) => Number(s.querySelector(c)?.getAttribute("width"));
    const x = (c: string) => Number(s.querySelector(c)?.getAttribute("x"));
    return { box: s.getAttribute("viewBox"), stretch: s.getAttribute("preserveAspectRatio"), parts: [w(".fsw-seg--head"), w(".fsw-seg--ots"), w(".fsw-seg--sib")], starts: [x(".fsw-seg--head"), x(".fsw-seg--ots"), x(".fsw-seg--sib")] };
  }));
  expect(bars.map((b) => b.parts)).toEqual([[18, 514, 16], [18, 514, 32], [18, 514, 48], [25, 514, 4080], [25, 514, 4080]]);
  for (const b of bars) {
    expect(b).toMatchObject({ box: "0 0 4619 10", stretch: "none" });
    expect(b.starts).toEqual([0, b.parts[0]!, b.parts[0]! + b.parts[1]!]);
  }
  // The tree: five numbered leaves at the top, the last two at the bottom, and a text alternative that says so.
  await expect(fig.locator(".fsw-tree .fe-leaf")).toHaveText(["0", "1", "2", "3", "4", "255", "254"]);
  await expect(fig.locator(".fsw-draw[role='img']")).toHaveAttribute("aria-label", /unbalanced tree of depth 255.*the leaf at depth 1 is numbered 0.*255 on the left and 254 on the right/);
  await has(fig, ["133,326 compressions", "255 to 509 SHA-256 compressions", "16 bytes per level; 17 where the leaf index field gains a byte", "256, one per leaf"]);
});

test("a stateful signature byte by byte: 548 of 5,777, six fields whose offsets run on from each other", async ({ page }) => {
  const fig = page.locator("#fig-stateful-bytes");
  await expect(fig.locator("[data-steps-controls]")).toHaveCount(0);
  await has(fig, ["548 bytes", "5,777", "byte 0: 254, the leaf's height", "bytes 1 to 16: the randomizer", "byte 17: the leaf index, 1", "bytes 18 and 19: the counter",
    "32 chain values", "1 sibling hash", "255 marks a stateless signature", "the indicator byte (253, then 252) and the number of sibling hashes (2, then 3)"]);
  await expect(fig.locator(".fsy-cells--20 > *")).toHaveCount(20);
  await expect(fig.locator(".fsy-cells--33 > *")).toHaveCount(33);
  await expect(fig.locator(".fsy-cells--33 > .ff-node--key")).toHaveCount(32);
  await expect(fig.locator(".fsy-cells--33 > .ff-node--auth")).toHaveCount(1);
  // The offsets, in the fold: six fields, 548 bytes.
  const rows = await fig.locator("details.fx-more .chp-row").evaluateAll((rs) => rs.map((r) => [(r.querySelector("dt")?.textContent ?? "").trim(), (r.querySelector("dd")?.textContent ?? "").replace(/\s+/g, " ").trim()]));
  expect(rows.map((r) => r[0])).toEqual(["Byte 0 (1 byte)", "Bytes 1 to 16 (16)", "Byte 17 (1)", "Bytes 18 and 19 (2)", "Bytes 20 to 531 (512)", "Bytes 532 to 547 (16)", "Total: 548 bytes"]);
  const sizes = rows.slice(0, 6).map((r) => Number(/\((\d+)/.exec(r[0]!)?.[1]));
  expect(sizes).toEqual([1, 16, 1, 2, 512, 16]);
  expect(sizes.reduce((a, b) => a + b, 0)).toBe(548);
});

test("the two shapes: drawings, four rows of facts beside them, four more in the fold, one verifier", async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto(ROUTE);
  const fig = page.locator("#fig-shapes");
  await expect(fig.locator(".fsh-name")).toHaveText(["Unbalanced", "Balanced"]);
  // Unbalanced at depth 5: six leaves, one per level and two at the bottom. Balanced at depth 3: eight, all in one row.
  const u = fig.locator(".fsh-tree--u"), b = fig.locator(".fsh-tree--b");
  expect((await u.locator(".fe-leaf").allInnerTexts()).map(Number).sort((x, y) => x - y)).toEqual([0, 1, 2, 3, 4, 5]);
  await expect(b.locator(".fe-leaf")).toHaveText(["0", "1", "2", "3", "4", "5", "6", "7"]);
  const uTops = await u.locator(".fe-leaf").evaluateAll((els) => els.map((e) => [Number(e.textContent), Math.round(e.getBoundingClientRect().top), Math.round(e.getBoundingClientRect().left)]));
  const top = Object.fromEntries(uTops.map(([c, t]) => [c, t])), left = Object.fromEntries(uTops.map(([c, , l]) => [c, l]));
  for (let c = 0; c < 4; c++) expect(top[c + 1]!, `leaf ${c + 1} is below leaf ${c}`).toBeGreaterThan(top[c]!);
  expect(top[5]).toBe(top[4]); // the last two share the deepest level
  expect(left[5]!).toBeLessThan(left[4]!); // and the last counter takes the left one
  expect(await texts(fig.locator(".fsh-rh"))).toEqual(["Stateful signatures per key", "Signature size", "Depth", "In the specification's words"]);
  await has(fig, ["depth + 1: 32 at depth 31, 256 at depth 255", "256 at depth 8, about 1 million at depth 20", "548 bytes first, then 16 or 17 more each time except the last, up to 4,619 at depth 255",
    "660 at depth 8, 854 at depth 20 (computed)", "1 to 255; 255 recommended for most uses", "1 to 64; typically 8 to 20", "One verifier for both.", "Flags 2 to 255 are reserved",
    "309,054 at depth 31; 425,982 at depth 255", "547,649,022 at depth 20", "Sign only a few times", "Sign many times"]);
  await expect(fig.locator("details.fx-more .fev-full-row")).toHaveCount(4);
});

test("the size chart and the state flow keep their numbers and their eight cards", async ({ page }) => {
  const growth = page.locator("#fig-growth");
  await has(growth, ["548", "4,619", "5,777", "660", "854"]);
  const flow = page.locator("#fig-state-flow");
  await expect(flow).toHaveAttribute("data-steps-count", "8");
  expect(await titles(flow)).toHaveLength(8);
  await has(flow, ["counter", "durable"]);
});

test("the few-time key: the specification's picks 2 0 1, a second signature, the covered sets, and what 2^40 means", async ({ page }) => {
  const fig = page.locator("#fig-fors");
  await expect(fig).toHaveAttribute("data-steps-count", "6");
  expect(await texts(fig.locator(".ffo-num--pick"))).toEqual(["2", "0", "1"]);
  expect(await texts(fig.locator(".ffo-bits"))).toEqual(["10", "00", "01", "01", "00", "11"]);
  expect(await texts(fig.locator(".ffo-set"))).toEqual(["2 0 3", "1 0 1"]);
  // One secret is revealed by both signatures: a square split in two, 1 and 2.
  await expect(fig.locator(".ffo-sec--both")).toHaveCount(1);
  expect(await texts(fig.locator(".ffo-sec--both .ffo-by"))).toEqual(["1", "2"]);
  await has(fig, ["3 trees of 4 leaves. In SHRINCS: 10 trees of 8,192 leaves.", "It carries 3 secrets and 6 sibling hashes.", "4 of the 64 possible sets of picks",
    "10 secrets and 130 sibling hashes, 16 bytes each: 2,240 bytes", "13 bits per tree, from a 17-byte digest", "about 1.1 trillion: a bound, not a counter",
    "0.66%", "200 years of full blocks", "35 years", "1,000 signatures a second", "marked 1 2 where revealed by both"]);
});

test("the hypertree: the position 0110 11, five parts of the signature in order, three trees built of twenty-one", async ({ page }) => {
  const fig = page.locator("#fig-hypertree-walk");
  await expect(fig).toHaveAttribute("data-steps-count", "7");
  expect(await texts(fig.locator(".fhw-bit > b"))).toEqual(["0110", "11"]);
  expect(await texts(fig.locator(".fhw-sc"))).toEqual(["randomizer", "few-time signature", "tree signature, bottom layer", "tree signature, middle layer", "tree signature, top layer"]);
  await expect(fig.locator(".fhw-tree")).toHaveCount(3);
  await expect(fig.locator(".fhw-mark")).toHaveCount(3);
  await expect(fig.locator(".fhw-ghost")).toHaveCount(18);
  await has(fig.locator(".fhw-count"), ["3 built", "18 not built"]);
  await has(fig, ["3 layers of 4-leaf trees. In SHRINCS: 5 layers of 512-leaf trees.", "sk_prf", "a keyed hash of the message under it is the randomizer", "tree 6, leaf 3",
    "36 bits name the bottom tree and 9 bits the leaf: total height 45", "35 chain values and 9 sibling hashes: 704 bytes", "5 tree signatures: 3,520 bytes",
    "32 for the value signed, 3 for a checksum", "Who picks the position", "Nobody chooses it", "a security bound, not a count the signer keeps", "1,707,229", "467 to 2,792"]);
  // Each "signs" label stands left of its connector in the wide layout: it ends before the tree below begins to the right.
  await expect(fig.locator(".fhw-between .fhw-lab")).toHaveCount(2);
});

test("the stateless signature is drawn to scale: 1 + 16 + 2,240 + 3,520 = 5,777", async ({ page }) => {
  const fig = page.locator("#fig-stateless-bytes");
  await expect(fig.locator(".fx-small").first()).toContainText("Drawn to scale");
  const bar = fig.locator("svg.fsl-bar");
  await expect(bar).toHaveAttribute("viewBox", "0 0 5777 10");
  await expect(bar).toHaveAttribute("preserveAspectRatio", "none");
  const rects = await bar.locator("rect").evaluateAll((rs) => rs.map((r) => ({ cls: r.getAttribute("class") ?? "", x: Number(r.getAttribute("x")), w: Number(r.getAttribute("width")) })));
  const of = (kind: string) => rects.filter((r) => r.cls.includes(`fsl-r--${kind}`));
  expect(of("ind")).toEqual([expect.objectContaining({ x: 0, w: 1 })]);
  expect(of("plain")).toEqual([expect.objectContaining({ x: 1, w: 16 })]);
  // Ten few-time blocks (16 + 208 bytes) from byte 17, then five tree signatures (560 + 144 bytes) from byte 2,257.
  expect(of("key").map((r) => r.x)).toEqual([17, 241, 465, 689, 913, 1137, 1361, 1585, 1809, 2033, 2257, 2961, 3665, 4369, 5073]);
  expect(of("key").map((r) => r.w)).toEqual([...Array(10).fill(16), ...Array(5).fill(560)]);
  expect(of("auth").map((r) => r.w)).toEqual([...Array(10).fill(208), ...Array(5).fill(144)]);
  const last = of("auth").at(-1)!;
  expect(last.x + last.w).toBe(5777);
  // The enlargements: 17 one-byte cells, 14 values, 44 values.
  await expect(fig.locator(".fsl-cells--17 > *")).toHaveCount(17);
  await expect(fig.locator(".fsl-cells--14 > .ff-node--key")).toHaveCount(1);
  await expect(fig.locator(".fsl-cells--14 > .ff-node--auth")).toHaveCount(13);
  await expect(fig.locator(".fsl-cells--44 > .ff-node--key")).toHaveCount(35);
  await expect(fig.locator(".fsl-cells--44 > .ff-node--auth")).toHaveCount(9);
  // The offsets, in the fold.
  const fold = fig.locator("details.fx-more");
  expect((await texts(fold.locator(".chp-row > dt"))).slice(0, 4)).toEqual(["Byte 0 (1)", "Bytes 1 to 16 (16)", "Bytes 17 to 2,256 (2,240)", "Bytes 2,257 to 5,776 (3,520)"]);
  await has(fold, ["2,240", "3,520", "starting at 2,257; 2,961; 3,665; 4,369; 5,073", "361 values of 16 bytes: 1 + 140 + 220", "10.54 times", "7,856 bytes", "467 to 2,792"]);
  await expect(fig).not.toContainText(/not to scale/i);
  // The comparison strip that repeated Fig. 8's bars is gone.
  await expect(fig.locator(".fsl-cmp, svg.fsl-cbar")).toHaveCount(0);
});

test("the transaction walk tells the specification from the prototype on every card", async ({ page }) => {
  const fig = page.locator("#fig-sign-tx-steps");
  await expect(fig).toHaveAttribute("data-steps-count", "9");
  expect(await texts(fig.locator(".fst-rh"))).toEqual(["Set up", "Sign", "Spend and verify"]);
  const cards = fig.locator(".fst-card");
  await expect(cards).toHaveCount(9);
  // Cards 2, 3 and 7 are the prototype's alone and dashed; card 8 holds one check of each kind.
  expect(await cards.evaluateAll((els) => els.map((el, i) => (el.classList.contains("fst-card--net") ? i + 1 : 0)).filter(Boolean))).toEqual([2, 3, 7]);
  const tags = await cards.evaluateAll((els) => els.map((el) => [...el.querySelectorAll(".fst-head .fst-tag")].map((t) => (t.textContent ?? "").trim())));
  expect(tags).toEqual([["Specification"], ["One prototype, not normative"], ["One prototype, not normative"], ["Specification"], ["Specification", "State guide"], ["Specification"],
    ["One prototype, not normative"], ["One prototype, not normative", "Specification"], ["Specification", "State guide"]]);
  for (let i = 0; i < 9; i++) expect(await cards.nth(i).locator(".fst-head a").count(), `card ${i + 1}: a source link`).toBeGreaterThan(0);
  // What is signed is the 32-byte hash of the signature message, not the message itself.
  await has(cards.nth(2), ["32-byte hash", "of the signature message", "signature message: BIP 342", "context: empty"]);
  await expect(cards.nth(2).locator(".fst-body")).toHaveAttribute("aria-label", /builds the signature message BIP 342 describes and hashes it: a 32-byte hash of the signature message/);
  await has(fig, ["48-byte seed", "82 bytes", "OP_2 <32-byte root>", "1 type byte + 48-byte key = 49 bytes", "5,777 bytes", "counter: 0 → 1", "signature, 548 bytes",
    "18 header", "514 one-time signature", "16 sibling hash", "signature + 1 hash-type byte: 549 bytes", "Elements of up to 6,000 bytes", "255 to 509 SHA-256 compressions",
    "One counter never signs two different messages."]);
  await expect(fig.locator("figcaption")).toContainText("SHRINCSNET, one prototype on a test network, not normative");
});

test("what SHRINCS leans on, the two jobs of SHA-256, and the timeline", async ({ page }) => {
  const trust = page.locator("#fig-trust");
  expect(await texts(trust.locator(".ftr-row .ftr-prop > p > b"))).toEqual(["One-way.", "Random-looking when keyed.", "Every call distinct.", "Picks cannot be aimed.", "Not collision resistance."]);
  await has(trust, ["Four conditions on the signer"]);
  await expect(trust.locator(".ftr-conds .ftr-list > li")).toHaveCount(4);
  for (let i = 0; i < 4; i++) expect(await trust.locator(".ftr-conds .ftr-list > li").nth(i).locator("a").count(), `condition ${i + 1}: a source`).toBeGreaterThan(0);
  for (let i = 0; i < 5; i++) expect(await trust.locator(".ftr-row").nth(i).locator("a").count(), `row ${i + 1}: a source`).toBeGreaterThan(0);

  const sha = page.locator("#fig-sha256-in-bitcoin");
  await has(sha, ["FIPS 180-2, 2002", "80", "32-byte output", "255 to 2,792"]);
  expect(await texts(sha.locator(".fsb-verdicts .fsb-tag"))).toEqual(["Same", "Same", "Same", "Not the same", "Not the same", "Not the same", "Not the same", "No link"]);
  for (const f of await texts(sha.locator(".fsb-verdicts .fsb-say"))) expect(f.split(/\s+/).length, f).toBeLessThanOrEqual(10);
  await expect(sha.locator("details.fx-more .fev-full-row")).toHaveCount(8);

  const tl = page.locator("#fig-timeline");
  expect(await texts(tl.locator(".tln-pt:not(.tln-head) .tln-year"))).toEqual(["1979", "1985", "2002", "2009", "2018", "2020", "2024", "2026"]);
  await has(tl, ["RFC 8391 specifies XMSS; SHRINCS's stateful path is a variant of it", "BIP 340 specifies Schnorr signatures for secp256k1", "6 years"]);
});

test("\"Drawn small\" lines give the real parameters beside the toy", async ({ page }) => {
  const want: [string, RegExp][] = [
    ["#fig-chain-steps", /32 chains and digits 0 to 15/], ["#fig-merkle-steps", /255 levels deep, with 256 leaves/], ["#fig-two-paths", /255 levels deep, with 256 one-time keys\./],
    ["#fig-fors", /10 trees of 8,192 leaves/], ["#fig-hypertree-walk", /5 layers of 512-leaf trees/], ["#fig-checksum", /32 and 3, 35 chains in all/],
  ];
  for (const [id, re] of want) expect((await texts(page.locator(`${id} .fx-small`))).join(" "), id).toMatch(re);
});
