// Notification lint (REQ-1218): PR titles, bodies and commit messages must not create GitHub notifications or
// cross-repo backlinks toward upstream. These are errors (binding in shrincs-gate).
import { err, type Issue } from "./issues.ts";

/** Replace fenced code blocks and inline code spans with spaces, keeping line/column positions (linear-time O(L)). */
export function maskCode(text: string): string {
  const blank = (s: string) => s.replace(/[^\n]/g, " ");
  let out = text.replace(/^( {0,3})(`{3,}|~{3,})[^\n]*\n[\s\S]*?(?:^ {0,3}\2[`~]*[ \t]*$|(?![\s\S]))/gm, blank);
  // Single-pass CommonMark inline code span scanner (never spans blank lines; no catastrophic backtracking).
  const chars = out.split("");
  let i = 0;
  while (i < chars.length) {
    if (chars[i] !== "`") { i++; continue; }
    let ticks = 0;
    while (i + ticks < chars.length && chars[i + ticks] === "`") ticks++;
    let j = i + ticks;
    let found = -1;
    while (j < chars.length) {
      if (chars[j] === "\n" && chars[j + 1] === "\n") break; // never span blank lines
      if (chars[j] === "`") {
        let close = 0;
        while (j + close < chars.length && chars[j + close] === "`") close++;
        if (close === ticks) { found = j + close; break; }
        j += close;
        continue;
      }
      j++;
    }
    if (found !== -1) {
      for (let k = i; k < found; k++) if (chars[k] !== "\n") chars[k] = " ";
      i = found;
    } else {
      i += ticks;
    }
  }
  return chars.join("");
}

/** In DCO trailer lines the `<email>` part is allowed (REQ-1218); require strict email syntax so mentions cannot hide inside `<...>`. */
function maskTrailerEmails(text: string): string {
  return text.replace(/^(Signed-off-by:[^<\n]*)(<[^<>\s@]+@[^<>\s]+>)/gim, (_m, a: string, b: string) => a + " ".repeat(b.length));
}

const MENTION = /(?<![\w@./\\+-])@([A-Za-z0-9](?:[A-Za-z0-9]|-(?=[A-Za-z0-9])){0,38})(?:\/[A-Za-z0-9_.-]+)?(?![\w@-])/g;
const CROSS_REF = /(?<![\w/.-])[A-Za-z0-9][\w.-]*\/[\w.-]+#\d+(?!\w)/g;

function lineOf(text: string, idx: number): number {
  let n = 1;
  for (let i = 0; i < idx; i++) if (text.charCodeAt(i) === 10) n++;
  return n;
}

/**
 * Lint PR text. `where` names the field (e.g. "PR title", "commit 1"). `upstreamOrgs` comes from policy/content-lint.yaml.
 * Allowed: emails in Signed-off-by trailers, anything in code spans/fences, `owner/repo@<sha>`, commit-pinned blob URLs.
 */
export function lintNotifications(text: string, where: string, upstreamOrgs: string[]): Issue[] {
  const out: Issue[] = [];
  const masked = maskTrailerEmails(maskCode(text));
  // Strip URLs in a single O(L) pass so their paths are not mistaken for mentions or cross-refs; check upstream issue/PR/discussion/commit URLs.
  const orgs = upstreamOrgs.map((o) => o.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|");
  const urlRe = /\bhttps?:\/\/[^\s<>)\]]+/gi;
  const upstreamRe = orgs ? new RegExp(`^https?://(?:www\\.)?github\\.com/(?:${orgs})/[^/\\s]+/(?:issues|pull|discussions|commit)/\\S+`, "i") : null;
  const noUrls = masked.replace(urlRe, (url, offset: number) => {
    if (upstreamRe?.test(url)) {
      out.push(err(where, "notify.upstream-url", `line ${lineOf(masked, offset)}: clickable upstream issue/PR URL ${url} creates a backlink; put it in a code span`));
    }
    return " ".repeat(url.length);
  });
  for (const m of noUrls.matchAll(MENTION)) {
    out.push(err(where, "notify.mention", `line ${lineOf(noUrls, m.index)}: standalone mention ${m[0]} would notify someone; put it in a code span`));
  }
  for (const m of noUrls.matchAll(CROSS_REF)) {
    out.push(err(where, "notify.cross-ref", `line ${lineOf(noUrls, m.index)}: ${m[0]} autolinks an issue in another repository; put it in a code span`));
  }
  return out;
}
