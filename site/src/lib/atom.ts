import type { ActivityItem } from "./data.ts";
import { hrefFor, snapshotTime } from "./data.ts";
import { config } from "./config.ts";

// Strip XML 1.0 illegal control characters and non-characters (\uFFFE, \uFFFF) before XML escaping.
// eslint-disable-next-line no-control-regex
const XML10_ILLEGAL_RE = /[\u0000-\u0008\u000B\u000C\u000E-\u001F\uFFFE\uFFFF]/g;
const esc = (s: string) => s.replace(XML10_ILLEGAL_RE, "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
const iso = (s: string) => {
  const t = Date.parse(s);
  return Number.isFinite(t) ? new Date(t).toISOString() : "1970-01-01T00:00:00.000Z";
};

/** Atom 1.0 feed. All values are escaped as text; no contributor HTML is embedded. */
export function atomFeed(title: string, selfPath: string, items: ActivityItem[]): Response {
  const origin = config.siteOrigin;
  const updated = items[0] ? iso(items[0].at) : iso(snapshotTime);
  const entries = items.slice(0, 200).map((i, n) => {
    const link = `${origin}${hrefFor(i.object) ?? "/activity/"}`;
    const text = `${i.actor} ${i.action} ${i.object}${i.detail ? ` (${i.detail})` : ""}`;
    return `  <entry>
    <id>tag:${new URL(origin).host},2026:activity:${esc(i.object)}:${esc(i.action)}:${iso(i.at)}:${n}</id>
    <title>${esc(text)}</title>
    <updated>${iso(i.at)}</updated>
    <author><name>${esc(i.actor)}</name></author>
    <link href="${esc(link)}"/>
    <summary type="text">${esc(text)}</summary>
  </entry>`;
  });
  const xml = `<?xml version="1.0" encoding="utf-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <title>${esc(title)}</title>
  <id>${esc(origin + selfPath)}</id>
  <link rel="self" href="${esc(origin + selfPath)}"/>
  <link href="${esc(origin)}/activity/"/>
  <updated>${updated}</updated>
${entries.join("\n")}
</feed>
`;
  return new Response(xml, { headers: { "content-type": "application/atom+xml; charset=utf-8" } });
}
