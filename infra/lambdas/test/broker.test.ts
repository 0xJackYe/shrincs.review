import { createVerify } from "node:crypto";
import { describe, expect, it } from "vitest";
import { Broker, BrokerConfigError, JWT_BACKDATE_S, mintAppJwt, parseScope, withinScope, type BrokerConfig } from "../broker/core.ts";
import { brokerFromEnv } from "../broker/main.ts";
import { BrokerTokenSource } from "../lib/broker-client.ts";
import { FakeInvoker, FakeKmsSigner, fakeFetch, jsonResponse, type FakeRequest } from "../lib/fakes.ts";

const API = "https://api.github.test";
const T0 = 1_800_000_000_000;

function verifyJwt(jwt: string, signer: FakeKmsSigner) {
  const [h, c, s] = jwt.split(".");
  const ok = createVerify("RSA-SHA256").update(`${h}.${c}`).verify(signer.publicKey, Buffer.from(s!, "base64url"));
  return { ok, header: JSON.parse(Buffer.from(h!, "base64url").toString()), claims: JSON.parse(Buffer.from(c!, "base64url").toString()) };
}

function setup(over: Partial<BrokerConfig> = {}, granted?: Record<string, string>) {
  const signer = new FakeKmsSigner();
  let now = T0;
  let n = 0;
  const f = fakeFetch((r: FakeRequest) => {
    if (r.method === "POST" && r.url.pathname === "/app/installations/42/access_tokens") {
      const body = JSON.parse(r.body) as { permissions: Record<string, string> };
      return jsonResponse({ token: `ghs_minted${++n}aaaaaaaaaaaaaaaaaaaa`, expires_at: new Date(now + 3600_000).toISOString(), permissions: granted ?? { ...body.permissions, metadata: "read" } }, 201);
    }
    if (r.method === "GET" && r.url.pathname === "/app/hook/deliveries") {
      return jsonResponse([
        { id: 3, guid: "g3", delivered_at: new Date(T0 - 1000).toISOString(), redelivery: false, status: "OK", status_code: 502, event: "pull_request", action: "opened" },
        { id: 2, guid: "g2", delivered_at: new Date(T0 - 99_000_000).toISOString(), redelivery: false, status: "OK", status_code: 200, event: "push", action: null },
      ]);
    }
    if (r.method === "POST" && /^\/app\/hook\/deliveries\/\d+\/attempts$/.test(r.url.pathname)) return r.url.pathname.includes("/13/") ? jsonResponse({ message: "x" }, 422) : jsonResponse({}, 202);
    return undefined;
  });
  const config: BrokerConfig = {
    app: "bot", mode: "installation-token", scope: { contents: "read", checks: "write" }, keyId: "alias/app", appId: "12345", installationId: "42", contentRepo: "shrincsnet/shrincs.review", apiBase: API, ...over,
  };
  const broker = new Broker(config, { signer, fetch: f, sleep: async () => {}, now: () => now });
  return { broker, signer, f, advance: (ms: number) => (now += ms) };
}

describe("broker", () => {
  it("mints an RS256 App JWT with iat −60 s, exp ≤ 10 min, iss = App ID, verifiable with the public key", async () => {
    const signer = new FakeKmsSigner();
    const jwt = await mintAppJwt(signer, "alias/app", "12345", T0);
    const v = verifyJwt(jwt, signer);
    expect(v.ok).toBe(true);
    expect(v.header).toEqual({ alg: "RS256", typ: "JWT" });
    expect(v.claims.iss).toBe("12345");
    expect(v.claims.iat).toBe(T0 / 1000 - JWT_BACKDATE_S);
    expect(v.claims.exp - T0 / 1000).toBeLessThanOrEqual(600);
    expect(v.claims.exp).toBeGreaterThan(T0 / 1000);
    expect(jwt).not.toMatch(/[=+/]/);
    expect(signer.calls[0]!.keyId).toBe("alias/app");
  });

  it("requests a token with the fixed scope and one repository, whatever the caller asks for", async () => {
    const { broker, f, signer } = setup();
    const r = (await broker.handle({ action: "token", permissions: { administration: "write" }, repositories: ["other"] } as never)) as { token: string; permissions: Record<string, string> };
    expect(r.token).toMatch(/^ghs_minted1/);
    const req = f.requests[0]!;
    expect(JSON.parse(req.body)).toEqual({ repositories: ["shrincs.review"], permissions: { contents: "read", checks: "write" } });
    const jwt = req.headers.authorization!.replace(/^Bearer /, "");
    const v = verifyJwt(jwt, signer);
    expect(v.ok).toBe(true);
    expect(v.claims.iss).toBe("12345");
  });

  it("caches the installation token for 50 minutes", async () => {
    const { broker, f, advance } = setup();
    const a = await broker.installationToken();
    advance(49 * 60_000);
    const b = await broker.installationToken();
    expect(b.token).toBe(a.token);
    expect(f.requests.length).toBe(1);
    advance(2 * 60_000);
    const c = await broker.installationToken();
    expect(c.token).not.toBe(a.token);
    expect(f.requests.length).toBe(2);
  });

  it("refuses a token GitHub granted wider than the fixed scope", async () => {
    const { broker } = setup({}, { contents: "write", checks: "write", metadata: "read" });
    await expect(broker.installationToken()).rejects.toThrow(/outside the fixed scope/);
    expect(withinScope({ contents: "read", metadata: "read" }, { contents: "write" })).toBe(true);
    expect(withinScope({ issues: "read" }, { contents: "write" })).toBe(false);
  });

  it("validates BROKER_SCOPE and refuses forbidden permissions", () => {
    expect(parseScope('{"contents":"read"}', "installation-token")).toEqual({ contents: "read" });
    expect(() => parseScope("[]", "installation-token")).toThrow(BrokerConfigError);
    expect(() => parseScope("{}", "installation-token")).toThrow(/empty/);
    expect(() => parseScope('{"workflows":"write"}', "installation-token")).toThrow(/never brokered/);
    expect(() => parseScope('{"contents":"admin"}', "installation-token")).toThrow(/read or write/);
    expect(parseScope(undefined, "reconciler")).toEqual({});
  });

  it("reconciler mode lists and redelivers itself and never returns a token or JWT", async () => {
    const { broker, f } = setup({ mode: "reconciler", scope: {} });
    await expect(broker.handle({ action: "token" })).rejects.toThrow(/supports only/);
    await expect(broker.handle({})).rejects.toThrow(/supports only/);
    await expect(broker.installationToken()).rejects.toThrow(/never returns tokens/);
    const list = await broker.handle({ action: "list-deliveries", since: new Date(T0 - 3600_000).toISOString() });
    expect(list).toEqual({ deliveries: [{ id: "3", guid: "g3", delivered_at: new Date(T0 - 1000).toISOString(), redelivery: false, status_code: 502, event: "pull_request", action: "opened" }], truncated: false });
    // IDs are decimal strings (int64-exact); safe-integer numbers are still accepted.
    const red = await broker.handle({ action: "redeliver", ids: ["3", 13] });
    expect(red).toEqual({ results: [{ id: "3", ok: true }, { id: "13", ok: false, status: 422 }] });
    for (const bad of [[0], [-1], [1.5], [2 ** 53], ["03"], ["1e3"], ["9223372036854775808"], [null], [{}]])
      await expect(broker.handle({ action: "redeliver", ids: bad })).rejects.toThrow(/positive int64/);
    await expect(broker.handle({ action: "redeliver", ids: ["9223372036854775807"] })).resolves.toEqual({ results: [{ id: "9223372036854775807", ok: true }] });
    const all = JSON.stringify([list, red]);
    expect(all).not.toMatch(/eyJ|ghs_|Bearer/);
    expect(f.requests.every((r) => r.headers.authorization?.startsWith("Bearer eyJ"))).toBe(true);
  });

  it("reconciler mode returns next_cursor when truncated and accepts cursor to continue paging", async () => {
    const signer = new FakeKmsSigner();
    const f = fakeFetch((r: FakeRequest) => {
      if (r.method === "GET" && r.url.pathname === "/app/hook/deliveries") {
        const page = Number(r.url.searchParams.get("cursor") ?? "1");
        const next = page < 3 ? `<${API}/app/hook/deliveries?per_page=100&cursor=${page + 1}>; rel="next"` : "";
        return jsonResponse(
          [{ id: 100 - page, guid: `g${page}`, delivered_at: new Date(T0 - page * 1000).toISOString(), redelivery: false, status: "OK", status_code: 502, event: "push", action: null }],
          200,
          next ? { link: next } : {},
        );
      }
      return undefined;
    });
    const broker = new Broker(
      { app: "bot", mode: "reconciler", scope: {}, keyId: "alias/app", appId: "12345", installationId: "42", contentRepo: "shrincsnet/shrincs.review", apiBase: API },
      { signer, fetch: f, sleep: async () => {}, now: () => T0 },
    );
    const first = (await broker.handle({ action: "list-deliveries", since: new Date(T0 - 3600_000).toISOString(), max_pages: 2 })) as { deliveries: { guid: string }[]; truncated: boolean; next_cursor?: string };
    expect(first.deliveries.map((d) => d.guid)).toEqual(["g1", "g2"]);
    expect(first.truncated).toBe(true);
    expect(first.next_cursor).toBe("3");
    const second = (await broker.handle({ action: "list-deliveries", since: new Date(T0 - 3600_000).toISOString(), max_pages: 2, cursor: first.next_cursor })) as { deliveries: { guid: string }[]; truncated: boolean; next_cursor?: string };
    expect(second.deliveries.map((d) => d.guid)).toEqual(["g3"]);
    expect(second.truncated).toBe(false);
    expect(second.next_cursor).toBeUndefined();
  });

  it("reads configuration from env only and rejects bad config", () => {
    const env = { BROKER_APP: "bot", KMS_KEY_ID: "alias/k", GITHUB_APP_ID: "1", GITHUB_INSTALLATION_ID: "2", CONTENT_REPO: "shrincsnet/shrincs.review", AWS_REGION: "us-east-1", BROKER_SCOPE: '{"contents":"read"}' };
    const signer = new FakeKmsSigner();
    expect(brokerFromEnv(env, { signer }).config.scope).toEqual({ contents: "read" });
    expect(brokerFromEnv({ ...env, BROKER_MODE: "reconciler", BROKER_SCOPE: undefined }, { signer }).config.mode).toBe("reconciler");
    expect(() => brokerFromEnv({ ...env, BROKER_SCOPE: undefined }, { signer })).toThrow(/BROKER_SCOPE/);
    expect(() => brokerFromEnv({ ...env, KMS_KEY_ID: "" }, { signer })).toThrow(/KMS_KEY_ID/);
    expect(() => brokerFromEnv({ ...env, GITHUB_APP_ID: "abc" }, { signer })).toThrow(/numeric/);
  });

  it("callers reach the broker through BrokerTokenSource and reuse the token until near expiry", async () => {
    const { broker, advance } = setup();
    const inv = new FakeInvoker({ "shrincs-review-broker-hygiene": (p) => broker.handle(p) });
    let now = T0;
    const src = new BrokerTokenSource(inv, "shrincs-review-broker-hygiene", () => now);
    const t1 = await src.token();
    expect(inv.calls[0]!.payload).toEqual({ action: "token" });
    now += 30 * 60_000;
    expect(await src.token()).toBe(t1);
    expect(inv.calls.length).toBe(1);
    now += 30 * 60_000; // past expiry − 5 min
    advance(60 * 60_000);
    expect(await src.token()).not.toBe(t1);
    expect(inv.calls.length).toBe(2);
  });
});
