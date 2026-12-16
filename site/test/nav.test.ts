// The navigation table (site/src/lib/nav.ts) is the site's information architecture: eight entries, one page each,
// and every other page a drill-down of exactly one of them (owner amendment 6; updated 2026-12-15).
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { profileKeys } from "../src/lib/profile-urls.ts";
import { HEADER_LINKS, JOIN, NAV, backLinkFor, currentFor, entryFor, isEntryPage } from "../src/lib/nav.ts";

// The e2e route list, read from the spec so a route added there is checked here too.
const spec = readFileSync(join(__dirname, "../../tests/e2e/site.spec.ts"), "utf8");
const ROUTES = [...(spec.match(/const ROUTES = \[([\s\S]*?)\];/)?.[1] ?? "").matchAll(/"([^"]+)"/g)].map((m) => m[1]!);

describe("profile routes", () => {
  it("reserves numeric URLs and uses one named page for logins that differ only in case", () => {
    const keys = profileKeys([
      { id: 1, login: "First-Name" },
      { id: 2, login: "u1" },
      { id: 3, login: "first-name" },
      { id: 4, login: null },
      { id: 5, login: "u5" },
      { id: 6, login: "u6-dev" },
      { id: 7, login: "U1" },
      { id: 8, login: "U8" },
      { id: 9, login: "U9-dev" },
    ]);
    expect([...keys.values()]).toEqual(["First-Name", "u2", "u3", "u4", "u5", "u6-dev", "u7", "u8", "U9-dev"]);
  });

  it("keeps finder keys distinct when a login repeats or matches a numeric fallback", () => {
    const keys = profileKeys([
      { id: 1, login: "example" },
      { id: 2, login: "example" },
      { id: 3, login: "EXAMPLE" },
      { id: 4, login: null },
      { id: 5, login: "u4" },
    ]);
    expect([...keys.values()]).toEqual(["example", "u2", "u3", "u4", "u5"]);
  });
});

describe("navigation table", () => {
  it("has the nine entries, in the owner's order", () => {
    expect(NAV.map((e) => e.label)).toEqual(["Findings", "Misalignment", "Atlas", "Graph", "Board", "Leaderboard", "What is SHRINCS?", "Join", "About"]);
    expect(NAV.map((e) => e.href)).toEqual(["/findings/", "/misalignment/", "/atlas/", "/atlas/graph/", "/board/", "/leaderboards/", "/shrincs/", "/join/", "/about/"]);
    expect(new Set(NAV.map((e) => e.id)).size).toBe(9);
  });

  it("splits the header into seven plain links and Join, its one button; the footer keeps all eight", () => {
    expect(HEADER_LINKS.map((e) => e.label)).toEqual(["Findings", "Misalignment", "Atlas", "Graph", "Board", "Leaderboard", "What is SHRINCS?", "About"]);
    expect(JOIN).toMatchObject({ id: "join", label: "Join", href: "/join/" });
    expect([...HEADER_LINKS, JOIN].map((e) => e.id).sort()).toEqual(NAV.map((e) => e.id).sort());
    expect(currentFor("/join/", JOIN)).toBe("page");
    for (const e of HEADER_LINKS) expect(currentFor("/join/", e)).toBeUndefined();
  });

  it("maps the eight entry pages to themselves, with no back link", () => {
    for (const e of NAV) {
      expect(entryFor(e.href)?.id, e.href).toBe(e.id);
      expect(isEntryPage(e.href), e.href).toBe(true);
      expect(backLinkFor(e.href), e.href).toBeNull();
      expect(currentFor(e.href, e), e.href).toBe("page");
      for (const other of NAV.filter((o) => o.id !== e.id)) expect(currentFor(e.href, other), `${e.href} vs ${other.id}`).toBeUndefined();
    }
  });

  it("gives the home page and the 404 page no entry and no back link", () => {
    for (const p of ["/", "", "/index.html", "/404/", "/404.html", "/no-such-page/"]) {
      expect(entryFor(p), p).toBeNull();
      expect(backLinkFor(p), p).toBeNull();
      for (const e of NAV) expect(currentFor(p, e), p).toBeUndefined();
    }
  });

  it("finds the e2e route list", () => {
    expect(ROUTES.length).toBeGreaterThan(35);
    expect(ROUTES).toContain("/");
    expect(ROUTES).toContain("/node/TASK-000001/");
  });

  it("maps every e2e route except the home page to an entry", () => {
    for (const route of ROUTES.filter((r) => r !== "/")) expect(entryFor(route), route).not.toBeNull();
  });

  it("marks exactly one header entry on every e2e route except the home page", () => {
    for (const route of ROUTES.filter((r) => r !== "/")) {
      const marks = NAV.map((e) => currentFor(route, e)).filter((m) => m !== undefined);
      expect(marks, route).toHaveLength(1);
      expect(marks[0], route).toBe(isEntryPage(route) ? "page" : "true");
      expect(backLinkFor(route) === null, route).toBe(isEntryPage(route));
    }
  });

  it("sends each drill-down to its section", () => {
    const cases: Record<string, string> = {
      "/findings/FND-000001/": "findings", "/findings/state/intake/": "findings", "/questions/": "findings", "/questions/QST-000001/": "findings",
      "/leads/": "findings", "/leads/LEAD-000001/": "findings", "/graveyard/": "findings",
      "/errata/": "findings", "/errata/PIN-R0-bip/": "findings", "/implementers/": "findings",
      "/atlas/core-protocol/": "atlas", "/atlas/core-consensus/": "atlas", "/atlas/core-node/": "atlas", "/atlas/auxiliary-apps/": "atlas", "/atlas/topic/fors-tree/": "atlas",
      "/board/kind/area-review/": "board", "/activity/": "board", "/activity/findings/": "board",
      "/leaderboards/reviews/30d/": "leaderboard", "/prizes/": "leaderboard", "/people/": "leaderboard", "/people/alice-fixture/": "leaderboard",
      "/baseline/": "shrincs", "/learn/": "shrincs",
      "/about/independence/": "about", "/about/governance/": "about", "/about/licenses/": "about", "/status/": "about", "/notices/": "about",
      "/notices/NOT-000001/": "about", "/audit/": "about", "/audit/op/claim/": "about", "/orchestrator/": "about", "/data/": "about",
    };
    for (const [path, id] of Object.entries(cases)) {
      expect(entryFor(path)?.id, path).toBe(id);
      expect(backLinkFor(path)?.id, path).toBe(id);
    }
  });

  it("sends node pages by id prefix: TASK and REV to Board; SPC, CON and PIN to What is SHRINCS?", () => {
    const cases: Record<string, string> = {
      "/node/TASK-000001/": "board", "/node/REV-000001/": "board",
      "/node/SPC-state-management/": "shrincs", "/node/CON-merkle-tree/": "shrincs", "/node/PIN-R0-bip/": "shrincs",
      "/node/IMP-bip-impl/": "shrincs", "/node/COD-bip-impl-sign/": "shrincs",
      "/node/FND-000001/": "findings", "/node/QST-000001/": "findings", "/node/LEAD-000001/": "findings", "/node/GRV-000001/": "findings", "/node/DEC-000002/": "findings",
    };
    for (const [path, id] of Object.entries(cases)) {
      expect(backLinkFor(path)?.id, path).toBe(id);
      expect(currentFor(path, NAV.find((e) => e.id === id)!), path).toBe("true");
    }
    expect(entryFor("/node/")).toBeNull();
  });

  it("ignores a missing trailing slash, a query and a fragment", () => {
    expect(isEntryPage("/findings")).toBe(true);
    expect(isEntryPage("/about/#independence")).toBe(true);
    expect(backLinkFor("/about/independence?x=1")?.id).toBe("about");
    expect(isEntryPage("/findings/index.html")).toBe(true);
  });
});
