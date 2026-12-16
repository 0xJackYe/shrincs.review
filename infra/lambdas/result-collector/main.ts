// Lambda entrypoint for `result-collector` (Node 22, ESM; reserved concurrency 5). Check runs go through
// `broker-collector` (checks:write). Requires a Node 22 runtime with node:zlib zstd (≥ 22.15, ADR 5032).
import { DynamoTable } from "../lib/aws/dynamodb.ts";
import { LambdaInvoker } from "../lib/aws/lambda.ts";
import { S3ObjectStore } from "../lib/aws/s3.ts";
import { CachedSecretStore } from "../lib/aws/secrets.ts";
import { BrokerTokenSource } from "../lib/broker-client.ts";
import { DEFAULT_REPO, makeLogger, readEnv, type Logger } from "../lib/env.ts";
import { GitHubClient } from "../lib/github.ts";
import type { FetchLike, FunctionInvoker, HeadableObjectStore, ScannableTable, SecretStore, TokenSource } from "../lib/ports.ts";
import { TaskApiClient } from "../lib/task-api.ts";
import { DynamoJobsTable } from "../dispatcher/jobs-table.ts";
import { makeHandler, type CollectorEvent } from "./handler.ts";
import type { CollectorConfig, CollectorDeps } from "./ports.ts";
import { ResultError } from "./result.ts";

export const REQUIRED_ENV = [
  "AWS_REGION",
  "CONTENT_REPO",
  "BROKER_FUNCTION_NAME", // broker-collector (checks:write)
  "JOBS_TABLE",
  "RESULTS_BUCKET",
  "ARTIFACTS_BUCKET",
  "ARTIFACTS_BASE_URL", // https://artifacts.shrincs.review
  "RESULT_MAX_MIB",
  "RUNNER_ROLE_ID", // unique ID of shrincs-runner-io: result keys are results/<id>:<instance-id>/ (CONTRACT §0)
] as const;

export function configFromEnv(env: Record<string, string | undefined>): CollectorConfig {
  const missing = REQUIRED_ENV.filter((k) => !env[k]);
  if (missing.length) throw new Error(`result-collector: missing env ${missing.join(", ")}`);
  const mib = (k: string, d: number) => {
    const n = Number(env[k] ?? d);
    if (!Number.isInteger(n) || n < 1) throw new Error(`result-collector: ${k} must be a positive integer`);
    return n * 1024 * 1024;
  };
  const base = env.ARTIFACTS_BASE_URL!.replace(/\/+$/, "");
  if (!/^https:\/\/[a-z0-9.-]+$/.test(base)) throw new Error("result-collector: ARTIFACTS_BASE_URL must be an https origin");
  if (!/^AROA[A-Z0-9]{12,}$/.test(env.RUNNER_ROLE_ID!)) throw new Error("result-collector: RUNNER_ROLE_ID must be an IAM role unique ID (AROA...)");
  return {
    runnerRoleId: env.RUNNER_ROLE_ID!,
    resultsBucket: env.RESULTS_BUCKET!, artifactsBucket: env.ARTIFACTS_BUCKET!, artifactsBaseUrl: base, repo: env.CONTENT_REPO!,
    resultMaxBytes: mib("RESULT_MAX_MIB", 100), unpackedMaxBytes: mib("RESULT_UNPACKED_MAX_MIB", 128), logMaxBytes: mib("LOG_MAX_MIB", 20),
  };
}

export interface CollectorPorts {
  invoker: FunctionInvoker;
  table: ScannableTable;
  store: HeadableObjectStore;
  secrets?: SecretStore;
  tokens?: TokenSource;
  fetch?: FetchLike;
  sleep?: (ms: number) => Promise<void>;
  now?: () => Date;
  logger?: Logger;
}

export function makeCollectorHandler(env: Record<string, string | undefined>, ports: CollectorPorts) {
  const e = readEnv(REQUIRED_ENV, ["GITHUB_API_BASE", "API_INTERNAL_URL", "TASK_API_BASE", "INTERNAL_HMAC_SECRET_ARN"] as const, { ...env, CONTENT_REPO: env.CONTENT_REPO ?? DEFAULT_REPO });
  const config = configFromEnv({ ...env, CONTENT_REPO: e.CONTENT_REPO });
  const log = ports.logger ?? makeLogger({ fn: "result-collector" });
  const now = ports.now ?? (() => new Date());
  const tokens = ports.tokens ?? new BrokerTokenSource(ports.invoker, e.BROKER_FUNCTION_NAME);
  const jobs = new DynamoJobsTable(ports.table, e.JOBS_TABLE, now);
  const apiBase = e.API_INTERNAL_URL ?? e.TASK_API_BASE;
  const apiClient = apiBase && e.INTERNAL_HMAC_SECRET_ARN && ports.secrets
    ? new TaskApiClient({
      base: apiBase,
      secret: () => ports.secrets!.getString(e.INTERNAL_HMAC_SECRET_ARN!),
      fetch: ports.fetch,
      sleep: ports.sleep,
      now,
    })
    : undefined;
  return async (event: CollectorEvent) => {
    const gh = new GitHubClient({ tokens, repo: e.CONTENT_REPO, baseUrl: e.GITHUB_API_BASE, fetch: ports.fetch, sleep: ports.sleep, budget: 10 });
    const deps: CollectorDeps = {
      config,
      jobs,
      s3: {
        // HeadObject first: an object over maxBytes is refused before any byte is buffered (the S3 event's size is
        // only a hint). The post-GET length check stays for an object replaced between HEAD and GET.
        getObject: async (r) => {
          const h = await ports.store.head(r.Bucket, r.Key);
          if (!h) throw new Error("result-collector: result object missing");
          if (h.size > r.maxBytes) throw new ResultError("too-large");
          const b = await ports.store.get(r.Bucket, r.Key);
          if (!b) throw new Error("result-collector: result object missing");
          if (b.byteLength > r.maxBytes) throw new ResultError("too-large");
          return b;
        },
        // Content-Disposition is not exposed by ObjectStore.put; S3/CloudFront serve inline by default.
        putObject: (r) => ports.store.put(r.Bucket, r.Key, r.Body, { contentType: r.ContentType, cacheControl: r.CacheControl }),
      },
      checks: {
        createCheckRun: (p) => gh.createCheckRun(p),
        updateCheckRun: (id, p) => gh.updateCheckRun(id, p),
      },
      ...(apiClient ? { api: { postEvent: (ev, delivery) => apiClient.postEvent(ev as unknown as Record<string, unknown>, delivery) } } : {}),
      now,
      log: (msg, data) => log.info(msg, data),
    };
    const r = await makeHandler(deps)(event);
    log.info("result-collector.github", { github_calls: gh.used });
    return r;
  };
}

let cached: ReturnType<typeof makeCollectorHandler> | undefined;

export async function handler(event: CollectorEvent) {
  cached ??= makeCollectorHandler(process.env, { invoker: new LambdaInvoker(), table: new DynamoTable(), store: new S3ObjectStore(), secrets: new CachedSecretStore() });
  return cached(event);
}
