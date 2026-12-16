// Lambda entrypoint for `mirror-webhook` (Function URL for `shrincs-mirror-bot` on `shrincsnet/review-*` mirrors).
import { CachedSecretStore } from "../lib/aws/secrets.ts";
import { SqsQueue } from "../lib/aws/sqs.ts";
import { makeLogger, readEnv } from "../lib/env.ts";
import type { FunctionUrlEvent } from "../webhook-ingest/handler.ts";
import { handleMirrorWebhook } from "./core.ts";

export const REQUIRED_ENV = [
  "WEBHOOK_SECRET_ARN",
  "FEEDBACK_QUEUE_URL",
  "ALLOWED_REPOS",
  "AWS_REGION",
] as const;

export const OPTIONAL_ENV = ["BOT_LOGINS"] as const;

const secrets = new CachedSecretStore();
const queue = new SqsQueue();

export async function handler(event: FunctionUrlEvent) {
  const cfg = readEnv(REQUIRED_ENV, OPTIONAL_ENV);
  const log = makeLogger({ fn: "mirror-webhook" });
  const webhookSecret = await secrets.getString(cfg.WEBHOOK_SECRET_ARN);
  const allowedRepos = cfg.ALLOWED_REPOS.split(",").map((s) => s.trim()).filter(Boolean);
  const botLogins = cfg.BOT_LOGINS ? cfg.BOT_LOGINS.split(",").map((s) => s.trim()).filter(Boolean) : undefined;
  const rawBody = event.isBase64Encoded
    ? Buffer.from(event.body ?? "", "base64").toString("utf8")
    : (event.body ?? "");

  const res = await handleMirrorWebhook(
    { headers: event.headers ?? {}, rawBody },
    { webhookSecret, allowedRepos, botLogins },
    {
      enqueue: async (msg) => {
        await queue.send(cfg.FEEDBACK_QUEUE_URL, JSON.stringify(msg));
      },
    },
  );
  log.info("mirror-webhook.handled", { statusCode: res.statusCode });
  return {
    statusCode: res.statusCode,
    headers: { "content-type": "application/json" },
    body: res.body,
  };
}
