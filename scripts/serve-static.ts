// Minimal static file server for e2e tests (no dependencies). Usage: bun scripts/serve-static.ts <dir> <port>
import { createServer } from "node:http";
import { existsSync, readFileSync, statSync } from "node:fs";
import { extname, join, normalize, resolve } from "node:path";

const root = resolve(process.argv[2] ?? "site/dist");
const port = Number(process.argv[3] ?? 4329);
const TYPES: Record<string, string> = {
  ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".json": "application/json",
  ".txt": "text/plain; charset=utf-8", ".svg": "image/svg+xml", ".xml": "application/atom+xml", ".png": "image/png",
};

createServer((req, res) => {
  const url = new URL(req.url ?? "/", "http://x");
  let p = normalize(join(root, decodeURIComponent(url.pathname)));
  if (!p.startsWith(root)) { res.writeHead(403).end(); return; }
  if (existsSync(p) && statSync(p).isDirectory()) p = join(p, "index.html");
  else if (!existsSync(p) && existsSync(`${p}.html`)) p = `${p}.html`;
  if (!existsSync(p)) {
    if (url.pathname.startsWith("/api/")) {
      res.writeHead(204).end();
      return;
    }
    const nf = join(root, "404.html");
    res.writeHead(404, { "content-type": "text/html; charset=utf-8" }).end(existsSync(nf) ? readFileSync(nf) : "not found");
    return;
  }
  res.writeHead(200, { "content-type": TYPES[extname(p)] ?? "application/octet-stream" }).end(readFileSync(p));
}).listen(port, "127.0.0.1", () => console.log(`serving ${root} on ${port}`));
