// Ports for result-collector. GitHub writes go through `broker-collector` (installation token, `checks:write`
// only); names follow the REST operations. S3/DynamoDB names follow the AWS SDK.
import type { JobsTablePort } from "../dispatcher/jobs.ts";

export interface CheckRunOutput {
  title: string;
  summary: string;
}

export interface CreateCheckRunParams {
  name: string;
  head_sha: string;
  external_id: string;
  status: "in_progress" | "completed";
  started_at?: string;
  completed_at?: string;
  conclusion?: "success" | "failure" | "timed_out" | "cancelled";
  details_url?: string;
  output: CheckRunOutput;
}

export type UpdateCheckRunParams = Omit<CreateCheckRunParams, "name" | "head_sha" | "external_id">;

export interface ChecksPort {
  /** POST /repos/{owner}/{repo}/check-runs */
  createCheckRun(p: CreateCheckRunParams): Promise<{ id: number }>;
  /** PATCH /repos/{owner}/{repo}/check-runs/{check_run_id} */
  updateCheckRun(checkRunId: number, p: UpdateCheckRunParams): Promise<void>;
}

export interface CollectorS3Port {
  /** GetObject; the adapter must refuse bodies over `maxBytes` (Range or ContentLength check) and buffer the rest. */
  getObject(req: { Bucket: string; Key: string; maxBytes: number }): Promise<Uint8Array>;
  /** PutObject of the sanitized public log. */
  putObject(req: { Bucket: string; Key: string; Body: string; ContentType: string; CacheControl: string; ContentDisposition: string }): Promise<void>;
}

export interface CollectorConfig {
  resultsBucket: string;
  /** Unique ID of `shrincs-runner-io`; only `results/<runnerRoleId>:<instance-id>/result.tar.zst` is collected. */
  runnerRoleId: string;
  artifactsBucket: string;
  /** Public origin of the artifacts bucket, e.g. https://artifacts.shrincs.review (no trailing slash). */
  artifactsBaseUrl: string;
  repo: string; // CONTENT_REPO
  resultMaxBytes: number; // compressed object (100 MiB)
  unpackedMaxBytes: number; // decompressed archive
  logMaxBytes: number; // published log body before the banner
}

export interface ExecutionAttestedPayload {
  type: "execution.attested";
  delivery_key: string;
  object: string;
  content_hash: string;
  job_type: string;
  status: "passed" | "failed" | "skipped" | "timeout" | "error";
  exit_code: number;
  duration_s: number;
  toolchain_digest: string | null;
  log_excerpt: string;
  check_url: string;
  at: string;
}

export interface CollectorApiPort {
  /** Signed POST /internal/events (idempotent by delivery_key). */
  postEvent(event: ExecutionAttestedPayload, deliveryKey: string): Promise<unknown>;
}

export interface CollectorDeps {
  config: CollectorConfig;
  jobs: JobsTablePort;
  s3: CollectorS3Port;
  checks: ChecksPort;
  /** Optional Task API port; when present, emits signed `execution.attested` events after posting the check run. */
  api?: CollectorApiPort;
  now(): Date;
  log(msg: string, data?: Record<string, unknown>): void;
}
