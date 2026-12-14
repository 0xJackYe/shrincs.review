// The AWS calls the train host makes (ADR 5098), signed with the API host's SigV4 code (no AWS SDK on hosts,
// ADR 5012): Lambda Invoke (broker-train, through the proxy), SQS receive/delete (proxy) and DynamoDB (gateway
// endpoint, NO_PROXY). Credentials come from the instance role (IMDSv2) and are refreshed before they expire.
import { getCredentials, proxyFor, type Fetch } from "../../host/src/aws.ts";

/** Bun's fetch with the proxy rules of the host and a per-request timeout (the API host's realFetch fixes 20 s). */
export function trainFetch(env: Record<string, string | undefined>, timeoutMs: (url: string) => number): Fetch {
  return async (url, init) => {
    const proxy = proxyFor(url, env);
    const res = await fetch(url, { method: init.method, headers: init.headers, body: init.body as never, signal: AbortSignal.timeout(timeoutMs(url)), ...(proxy ? { proxy } : {}) } as RequestInit);
    return { status: res.status, text: () => res.text() };
  };
}

/** Lambda invokes wait for hygiene (up to its 300 s timeout); SQS long polls 20 s; everything else 30 s. */
export const timeoutFor = (url: string): number => (/\/functions\/[^/]+\/invocations$/.test(url) ? 330_000 : /^https:\/\/sqs\./.test(url) ? 40_000 : 30_000);
import { sign, type Credentials } from "../../host/src/sigv4.ts";

export class Aws {
  private creds: (Credentials & { expiration?: string }) | undefined;
  readonly fetch: Fetch;

  constructor(readonly region: string, private readonly env: Record<string, string | undefined>, fetch?: Fetch, private readonly now: () => Date = () => new Date()) {
    this.fetch = fetch ?? trainFetch(env, timeoutFor);
  }

  private async credentials(): Promise<Credentials> {
    const c = this.creds;
    if (c && (!c.expiration || Date.parse(c.expiration) - 5 * 60_000 > this.now().getTime())) return c;
    this.creds = await getCredentials(this.fetch, this.env);
    return this.creds;
  }

  async request(service: string, url: string, method: string, headers: Record<string, string>, body: string): Promise<{ status: number; text: string }> {
    const signed = sign({ method, url, headers, body, region: this.region, service, credentials: await this.credentials(), date: this.now() });
    const res = await this.fetch(url, { method, headers: signed, body });
    return { status: res.status, text: await res.text() };
  }

  /** AWS JSON protocol call (`x-amz-target`). */
  async json<T>(service: string, host: string, target: string, version: "1.0" | "1.1", payload: unknown): Promise<T> {
    const url = `https://${host}/`;
    const r = await this.request(service, url, "POST", { "content-type": `application/x-amz-json-${version}`, "x-amz-target": target }, JSON.stringify(payload));
    if (r.status !== 200) throw new Error(`${target}: HTTP ${r.status} ${r.text.slice(0, 300)}`);
    return (r.text ? JSON.parse(r.text) : {}) as T;
  }

  /** Synchronous Lambda invoke. A function error (unhandled exception) is an error here too. */
  async invoke<T>(functionName: string, payload: unknown): Promise<T> {
    if (!/^[A-Za-z0-9_-]{1,64}$/.test(functionName)) throw new Error("bad function name");
    const url = `https://lambda.${this.region}.amazonaws.com/2015-03-31/functions/${functionName}/invocations`;
    const r = await this.request("lambda", url, "POST", { "content-type": "application/json" }, JSON.stringify(payload));
    if (r.status !== 200) throw new Error(`invoke ${functionName}: HTTP ${r.status} ${r.text.slice(0, 300)}`);
    const body = JSON.parse(r.text) as T & { errorMessage?: string; errorType?: string };
    if (body && typeof body === "object" && "errorType" in body) throw new Error(`invoke ${functionName}: ${body.errorType}`);
    return body;
  }

  sqsReceive(queueUrl: string, waitSeconds = 20, max = 10): Promise<{ Messages?: { MessageId: string; ReceiptHandle: string; Body: string }[] }> {
    return this.json("sqs", `sqs.${this.region}.amazonaws.com`, "AmazonSQS.ReceiveMessage", "1.0", { QueueUrl: queueUrl, WaitTimeSeconds: waitSeconds, MaxNumberOfMessages: max });
  }

  async sqsDelete(queueUrl: string, receipts: readonly string[]): Promise<void> {
    if (!receipts.length) return;
    await this.json("sqs", `sqs.${this.region}.amazonaws.com`, "AmazonSQS.DeleteMessageBatch", "1.0", {
      QueueUrl: queueUrl, Entries: receipts.map((r, i) => ({ Id: String(i), ReceiptHandle: r })),
    });
  }

  ddb<T>(op: "GetItem" | "PutItem" | "UpdateItem" | "DeleteItem" | "Query" | "BatchWriteItem", payload: unknown): Promise<T> {
    return this.json("dynamodb", `dynamodb.${this.region}.amazonaws.com`, `DynamoDB_20120810.${op}`, "1.0", payload);
  }
}

/** A DynamoDB conditional-check failure (someone else holds the lock). */
export const isConditionalFailure = (e: unknown): boolean => e instanceof Error && /ConditionalCheckFailedException/.test(e.message);
