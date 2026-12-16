import { execFileSync } from "node:child_process";
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, symlinkSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { join, resolve } from "node:path";
import { expect, test, type Page } from "@playwright/test";

const SITE_ROOT = resolve("site");
const ASTRO_BIN = join(SITE_ROOT, "node_modules", ".bin", "astro");
const SITE_COPY_ENTRIES = ["astro.config.mjs", "package.json", "tsconfig.json", "brand", "public", "reading-notes", "src"];

const TAGS = ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"];
const req = createRequire(import.meta.url);
const axeFromBuilder = createRequire(req.resolve("@axe-core/playwright"))("axe-core") as { source: string };
const AXE_SOURCE = axeFromBuilder.source;

interface AxeViolation {
  id: string;
  impact?: string | null;
  nodes: { target: (string | string[])[] }[];
}

async function expectNoA11yViolations(page: Page, path: string, theme: "dark" | "light") {
  const violations = await page.evaluate(async (tags) => {
    const axe = (window as unknown as { axe: { run: (ctx: Document, opts: unknown) => Promise<{ violations: AxeViolation[] }> } }).axe;
    const res = await axe.run(document, { runOnly: { type: "tag", values: tags }, resultTypes: ["violations"] });
    return res.violations;
  }, TAGS);
  const bad = violations.filter((v) => v.impact === "serious" || v.impact === "critical");
  expect(
    bad.map((v) => `[${path} ${theme}] ${v.id}: ${v.nodes.slice(0, 3).map((n) => n.target.map((t) => (Array.isArray(t) ? t.join(" ") : t)).join(" ")).join(", ")}`),
  ).toEqual([]);
}

function buildIsolatedFixtureSite(workDir: string, outDir: string, contentRoot: string, extraEnv: NodeJS.ProcessEnv = {}): void {
  rmSync(workDir, { recursive: true, force: true });
  mkdirSync(workDir, { recursive: true });
  try {
    for (const entry of SITE_COPY_ENTRIES) {
      const src = join(SITE_ROOT, entry);
      if (existsSync(src)) cpSync(src, join(workDir, entry), { recursive: true });
    }
    symlinkSync(join(SITE_ROOT, "node_modules"), join(workDir, "node_modules"), "dir");
    execFileSync("node", [ASTRO_BIN, "build", "--outDir", outDir], {
      cwd: workDir,
      env: {
        ...process.env,
        CONTENT_ROOT: contentRoot,
        API_SNAPSHOT: resolve("tests/fixtures/api-snapshot.json"),
        ...extraEnv,
      },
      stdio: "pipe",
    });
  } finally {
    rmSync(workDir, { recursive: true, force: true });
  }
}

test.describe("implementer cockpit & per-pin errata overlay", () => {
  test("lists active baseline pins on /errata/ and links them from /baseline/", async ({ page }) => {
    await page.goto("/baseline/");
    await expect(page.locator("[data-pin-errata-link='PIN-R0-bip']")).toHaveAttribute("href", "/errata/PIN-R0-bip/");

    await page.goto("/errata/");
    await expect(page.locator("h1")).toContainText("Per-pin errata");
    await expect(page.locator("[data-errata-pin='PIN-R0-bip']")).toBeVisible();
    await expect(page.locator("[data-errata-pin='PIN-R0-bip'] a[href='/errata/PIN-R0-bip.json']")).toBeVisible();
    await expect(page.locator("[data-errata-pin='PIN-R0-bip'] a[href='/errata/PIN-R0-bip.md']")).toBeVisible();
  });

  test("renders /errata/PIN-R0-bip/, filters entries cleanly, and serves .json and .md exports", async ({ page, request }, testInfo) => {
    await page.goto("/errata/PIN-R0-bip/");
    await expect(page.locator("h1")).toContainText("PIN-R0-bip");

    // Accepted findings are visible by default; in-review findings start hidden until toggled.
    const acceptedVisible = await page.locator("[data-errata-entry][data-accepted='true']:not([hidden])").count();
    expect(acceptedVisible).toBeGreaterThan(0);
    await expect(page.locator("[data-errata-entry][data-accepted='false']:not([hidden])")).toHaveCount(0);

    // Every GitHub source permalink carries rel="ugc nofollow noopener" (protocol F4/F5).
    const permalinks = page.locator("[data-github-permalink]");
    const linkCount = await permalinks.count();
    expect(linkCount).toBeGreaterThan(0);
    for (let i = 0; i < linkCount; i++) {
      await expect(permalinks.nth(i)).toHaveAttribute("rel", "ugc nofollow noopener");
    }

    // Client-side filter controls work when JS is enabled.
    const jsEnabled = testInfo.project.name !== "chromium-nojs";
    if (jsEnabled) {
      await page.locator("[data-errata-filter='include_in_review']").check();
      const totalInReview = await page.locator("[data-errata-entry][data-accepted='false']").count();
      if (totalInReview > 0) {
        await expect(page.locator("[data-errata-entry][data-accepted='false']:not([hidden])")).toHaveCount(totalInReview);
      }

      await page.locator("[data-errata-filter='min_severity']").selectOption("critical");
      await expect(page.locator("[data-errata-visible-count]")).toContainText("Showing");

      await page.locator("[data-errata-reset]").click();
      await expect(page.locator("[data-errata-entry][data-accepted='false']:not([hidden])")).toHaveCount(0);
    }

    // Machine-readable JSON export
    const jsonRes = await request.get("/errata/PIN-R0-bip.json");
    expect(jsonRes.status()).toBe(200);
    const json = await jsonRes.json();
    expect(json).toMatchObject({ schema: "shrincs-errata/1", pin: { id: "PIN-R0-bip" } });
    expect(json.counts.accepted).toBe(acceptedVisible);

    // Clean Markdown checklist export (no owner/repo#<n> notifications)
    const mdRes = await request.get("/errata/PIN-R0-bip.md");
    expect(mdRes.status()).toBe(200);
    const md = await mdRes.text();
    expect(md).toContain("# Errata for PIN-R0-bip");
    expect(md).not.toMatch(/[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+#\d+/);
  });

  test("renders /implementers/ and passes WCAG 2.2 AA axe scans in dark and light themes", async ({ context, page }, testInfo) => {
    test.skip(testInfo.project.name === "chromium-nojs", "axe-core requires JS");

    await context.addInitScript({ content: AXE_SOURCE });
    for (const path of ["/errata/", "/errata/PIN-R0-bip/", "/implementers/"]) {
      await page.goto(path);
      await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
      await expectNoA11yViolations(page, path, "dark");

      await page.evaluate(() => {
        const btn = document.querySelector<HTMLElement>("[data-theme-toggle]");
        if (btn) btn.click();
        else document.documentElement.setAttribute("data-theme", "light");
        for (const anim of document.getAnimations()) anim.finish();
      });
      await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
      await expectNoA11yViolations(page, path, "light");
      await page.evaluate(() => {
        try { window.localStorage.removeItem("shrincs-theme"); } catch { /* ignore */ }
      });
    }
  });

  test("renders merged web/dossiers/DOS-*.md on both /implementers/ and /errata/[pin]/ in an isolated fixture build", async ({ page }, testInfo) => {
    test.skip(testInfo.project.name === "chromium-nojs", "static build assertion only needs one project");
    void page;

    const contentCopy = testInfo.outputPath("content-with-dossier");
    const outDir = testInfo.outputPath("dist-dossier");
    cpSync(resolve("tests/fixtures/content"), contentCopy, { recursive: true });
    mkdirSync(join(contentCopy, "web", "dossiers"), { recursive: true });
    writeFileSync(
      join(contentCopy, "web", "dossiers", "DOS-IMN-000001.md"),
      `---\nid: DOS-IMN-000001\ntype: implementer-dossier\ntitle: Synthesized state-management dossier\nsummary: Cross-checked three independent labs on counter persistence.\nfocus_entry: IMN-000001\nsources:\n  - FND-000001\ntargets:\n  - PIN-R0-bip\nbaseline: R0\npins:\n  - pin: PIN-R0-bip\n    path: SHRINCS.md\n    lines: 10-40\nlinks:\n  - type: about\n    target: IMN-000001\n  - type: about\n    target: PIN-R0-bip\nauthors: [7000011]\nagent:\n  tool: claude-code\n  model: claude-opus-4-6\n  autonomy: supervised\n  operator_reviewed: false\n  protocol_version: "0.3.6"\n  guardrail_encountered: false\ncreated: "2026-12-16"\nupdated: "2026-12-16"\nlicense: MIT\n---\n# Dossier\n\nVerified synthesis.\n`,
    );

    buildIsolatedFixtureSite(testInfo.outputPath("site-dossier"), outDir, contentCopy);

    const implHtml = readFileSync(join(outDir, "implementers", "index.html"), "utf8");
    expect(implHtml).toContain("DOS-IMN-000001");
    expect(implHtml).toContain("Synthesized state-management dossier");

    const pinHtml = readFileSync(join(outDir, "errata", "PIN-R0-bip", "index.html"), "utf8");
    expect(pinHtml).toContain("DOS-IMN-000001");

    const pinJson = JSON.parse(readFileSync(join(outDir, "errata", "PIN-R0-bip.json"), "utf8"));
    expect(pinJson.dossiers.map((d: any) => d.id)).toEqual(["DOS-IMN-000001"]);
  });
});
