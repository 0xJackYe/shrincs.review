import { HttpServerResponse } from "effect/http";
import { describe, expect, it } from "vitest";
import { shareLargeBody } from "../src/app.ts";

const raw = (bytes: Uint8Array) => HttpServerResponse.setHeader(
  HttpServerResponse.raw(bytes, { status: 200, contentType: "application/json" }), "Cache-Control", "public, max-age=9",
);

describe("shareLargeBody", () => {
  it("sends a large body in slices of the one buffer, once per call", async () => {
    const bytes = new Uint8Array((1 << 20) + 12_345).map((_, i) => i % 251);
    for (let request = 0; request < 2; request++) {
      const web = HttpServerResponse.toWeb(shareLargeBody(raw(bytes)));
      expect(web.status).toBe(200);
      expect(web.headers.get("content-type")).toBe("application/json");
      expect(web.headers.get("cache-control")).toBe("public, max-age=9");
      expect(web.headers.get("content-length")).toBe(String(bytes.byteLength));
      const chunks: Uint8Array[] = [];
      for await (const chunk of web.body as unknown as AsyncIterable<Uint8Array>) chunks.push(chunk);
      expect(chunks.length).toBeGreaterThan(1);
      expect(chunks.every((c) => c.buffer === bytes.buffer)).toBe(true);
      expect(Buffer.compare(Buffer.concat(chunks), bytes)).toBe(0);
    }
  });

  it("handles a body that ends on a slice boundary", async () => {
    const bytes = new Uint8Array(1 << 20).fill(7);
    const sent = new Uint8Array(await HttpServerResponse.toWeb(shareLargeBody(raw(bytes))).arrayBuffer());
    expect(Buffer.compare(sent, bytes)).toBe(0);
  });

  it("leaves small and non-buffer bodies alone", () => {
    const small = raw(new Uint8Array(10));
    expect(shareLargeBody(small)).toBe(small);
    const text = HttpServerResponse.text("x".repeat(2 << 20));
    expect(shareLargeBody(text)).toBe(text);
  });
});
