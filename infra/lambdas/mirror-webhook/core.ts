/**
 * Isolated webhook ingest core for clean organizational mirror forks (`shrincs-mirror-bot`).
 *
 * Security invariants:
 * - Constant-time HMAC-SHA256 verification of `X-Hub-Signature-256`.
 * - Hard Protocol F4 check: drops any event whose `repository.full_name` is not inside `shrincsnet/` AND in `allowedRepos`.
 * - Drops self-triggered bot events to prevent feedback loops.
 * - Normalizes issue/PR label, comment, review, and close/merge payloads into `MirrorFeedbackQueueMessage` for SQS.
 */
import { createHash, createHmac, timingSafeEqual } from "node:crypto";
import { extractMirrorFindingIds } from "../../../checker/src/mirror-docs.ts";
import { assertOrgRepo } from "../lib/github.ts";

export const MAX_MIRROR_WEBHOOK_BYTES = 1_048_576;

export interface MirrorFeedbackQueueMessage {
  delivery_id: string;
  event_name: string;
  action: string;
  mirror_repo: string;
  github_number: number;
  finding_id: string | null;
  /** All constituent `FND-*` IDs declared on the mirror issue/PR body (for multi-finding curated issues/PRs). */
  finding_ids?: string[];
  actor_github_id: number;
  actor_login: string;
  labels: string[];
  body: string;
  review_state: string | null;
  pr_merged: boolean;
  received_at: string;
}

export interface MirrorWebhookConfig {
  webhookSecret: string;
  allowedRepos: readonly string[];
  botLogins?: readonly string[];
}

export interface MirrorWebhookDeps {
  enqueue: (msg: MirrorFeedbackQueueMessage) => Promise<void>;
  seenDelivery?: (hash: string) => Promise<boolean>;
  now?: () => Date;
}

export interface WebhookHttpRequest {
  headers: Record<string, string | undefined>;
  rawBody: string;
}

export interface WebhookHttpResponse {
  statusCode: number;
  body: string;
}

export function verifyGitHubSignature(secret: string, rawBody: string, headerValue: string | undefined): boolean {
  if (!headerValue || !headerValue.startsWith("sha256=")) return false;
  const expected = `sha256=${createHmac("sha256", secret).update(rawBody, "utf8").digest("hex")}`;
  const a = Buffer.from(headerValue, "utf8");
  const b = Buffer.from(expected, "utf8");
  return a.length === b.length && timingSafeEqual(a, b);
}

export function extractFindingIdsFromBody(body: string | null | undefined): string[] {
  if (!body) return [];
  return extractMirrorFindingIds(body);
}

export function extractFindingIdFromBody(body: string | null | undefined): string | null {
  return extractFindingIdsFromBody(body)[0] ?? null;
}

export const DEFAULT_MIRROR_BOT_LOGINS = ["shrincs-mirror-bot[bot]", "shrincs-review-bot[bot]"] as const;

/**
 * SEC-13: the finding markers of a mirror issue or PR, trusted only when a mirror bot wrote it and, for a pull
 * request, when its head is in the mirror repository itself (not a fork, and not a deleted one). Anyone can open an
 * issue with a marker in it: without this their thread would speak for that finding.
 */
export function extractTrustedFindingIds(
  item: { body?: unknown; user?: { login?: unknown } | null; head?: { repo?: { full_name?: unknown } | null } | null } | undefined,
  mirrorRepo: string,
  opts: { botLogins: ReadonlySet<string>; pullHeadRequired: boolean },
): string[] {
  const author = typeof item?.user?.login === "string" ? item.user.login.trim().toLowerCase() : "";
  if (!author || !opts.botLogins.has(author)) return [];
  if (opts.pullHeadRequired) {
    const head = item?.head?.repo?.full_name;
    if (typeof head !== "string" || head.trim().toLowerCase() !== mirrorRepo.toLowerCase()) return [];
  }
  return extractFindingIdsFromBody(typeof item?.body === "string" ? item.body : null);
}

function header(headers: Record<string, string | undefined>, name: string): string | undefined {
  const lower = name.toLowerCase();
  for (const [k, v] of Object.entries(headers)) {
    if (k.toLowerCase() === lower) return v;
  }
  return undefined;
}

export async function handleMirrorWebhook(
  req: WebhookHttpRequest,
  cfg: MirrorWebhookConfig,
  deps: MirrorWebhookDeps,
): Promise<WebhookHttpResponse> {
  if (Buffer.byteLength(req.rawBody, "utf8") > MAX_MIRROR_WEBHOOK_BYTES) {
    return { statusCode: 413, body: JSON.stringify({ error: "payload-too-large" }) };
  }
  const sig = header(req.headers, "x-hub-signature-256");
  if (!verifyGitHubSignature(cfg.webhookSecret, req.rawBody, sig)) {
    return { statusCode: 401, body: JSON.stringify({ error: "invalid-signature" }) };
  }

  const eventName = (header(req.headers, "x-github-event") ?? "").toLowerCase();
  const deliveryId = header(req.headers, "x-github-delivery") ?? createHash("sha256").update(req.rawBody).digest("hex");
  if (eventName === "ping") return { statusCode: 200, body: JSON.stringify({ ok: true, pong: true }) };

  let payload: Record<string, unknown>;
  try {
    payload = JSON.parse(req.rawBody) as Record<string, unknown>;
  } catch {
    return { statusCode: 400, body: JSON.stringify({ error: "invalid-json" }) };
  }

  const repoObj = payload.repository as { full_name?: unknown } | undefined;
  const repoFull = typeof repoObj?.full_name === "string" ? repoObj.full_name : "";
  const allowedSet = new Set(cfg.allowedRepos.map((r) => r.trim().toLowerCase()));
  try {
    assertOrgRepo(repoFull);
  } catch {
    return { statusCode: 202, body: JSON.stringify({ ignored: "outside-org" }) };
  }
  if (!allowedSet.has(repoFull.toLowerCase())) {
    return { statusCode: 202, body: JSON.stringify({ ignored: "repo-not-allowlisted" }) };
  }

  const sender = payload.sender as { id?: unknown; login?: unknown; type?: unknown } | undefined;
  const actorId = typeof sender?.id === "number" ? sender.id : 0;
  const actorLogin = typeof sender?.login === "string" ? sender.login : "";
  const botLogins = new Set((cfg.botLogins ?? DEFAULT_MIRROR_BOT_LOGINS).map((b) => b.toLowerCase()));
  if (!actorId || !actorLogin || sender?.type === "Bot" || botLogins.has(actorLogin.toLowerCase())) {
    return { statusCode: 202, body: JSON.stringify({ ignored: "bot-sender" }) };
  }

  const action = typeof payload.action === "string" ? payload.action : "";
  const supported = new Set(["issues", "issue_comment", "pull_request", "pull_request_review", "pull_request_review_comment"]);
  if (!supported.has(eventName)) {
    return { statusCode: 202, body: JSON.stringify({ ignored: "unsupported-event" }) };
  }

  const bodyHash = createHash("sha256").update(req.rawBody).digest("hex");
  if (deps.seenDelivery && (await deps.seenDelivery(bodyHash))) {
    return { statusCode: 200, body: JSON.stringify({ ok: true, duplicate: true }) };
  }

  const issueOrPr = (payload.issue ?? payload.pull_request) as
    | {
        number?: unknown;
        body?: unknown;
        labels?: Array<{ name?: unknown }>;
        merged?: unknown;
        user?: { login?: unknown };
        head?: { repo?: { full_name?: unknown } | null };
      }
    | undefined;
  const githubNumber = typeof issueOrPr?.number === "number" ? issueOrPr.number : 0;
  if (!githubNumber) {
    return { statusCode: 202, body: JSON.stringify({ ignored: "missing-number" }) };
  }

  const labels = Array.isArray(issueOrPr?.labels)
    ? issueOrPr!.labels.map((l) => (typeof l?.name === "string" ? l.name : "")).filter(Boolean)
    : [];
  const commentObj = (payload.comment ?? payload.review) as { body?: unknown; state?: unknown } | undefined;
  const bodyText = typeof commentObj?.body === "string" ? commentObj.body : "";
  const reviewState = typeof commentObj?.state === "string" ? commentObj.state : null;
  const findingIds = extractTrustedFindingIds(issueOrPr, repoFull, {
    botLogins,
    // `issue_comment` payloads on a PR carry no head: the author check decides alone, as GitHub lets no one edit it.
    pullHeadRequired: Boolean(payload.pull_request),
  });
  const findingId = findingIds[0] ?? null;

  const msg: MirrorFeedbackQueueMessage = {
    delivery_id: deliveryId,
    event_name: eventName,
    action,
    mirror_repo: repoFull,
    github_number: githubNumber,
    finding_id: findingId,
    finding_ids: findingIds,
    actor_github_id: actorId,
    actor_login: actorLogin,
    labels,
    body: bodyText,
    review_state: reviewState,
    pr_merged: issueOrPr?.merged === true,
    received_at: (deps.now ?? (() => new Date()))().toISOString(),
  };

  await deps.enqueue(msg);
  return { statusCode: 200, body: JSON.stringify({ ok: true, queued: deliveryId, finding_ids: findingIds }) };
}
