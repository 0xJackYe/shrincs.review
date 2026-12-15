// Minimal static file server for e2e tests (no dependencies). Usage: bun scripts/serve-static.ts <dir> <port>
import { createServer } from "node:http";
import { existsSync, lstatSync, readFileSync, realpathSync, statSync } from "node:fs";
import { extname, join, normalize, resolve, sep } from "node:path";

const root = resolve(process.argv[2] ?? "site/dist");
const port = Number(process.argv[3] ?? 4329);
const TYPES: Record<string, string> = {
  ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".json": "application/json",
  ".txt": "text/plain; charset=utf-8", ".svg": "image/svg+xml", ".xml": "application/atom+xml", ".png": "image/png",
};
const HEADERS = { "x-content-type-options": "nosniff" };

function withinRoot(p: string): boolean {
  if (p !== root && !p.startsWith(root + sep)) return false;
  if (!existsSync(p)) return true;
  if (lstatSync(p).isSymbolicLink()) return false;
  const realRoot = existsSync(root) ? realpathSync(root) : root;
  const realPath = realpathSync(p);
  return realPath === realRoot || realPath.startsWith(realRoot + sep);
}

createServer((req, res) => {
  const url = new URL(req.url ?? "/", "http://x");
  let decodedPath: string;
  try {
    decodedPath = decodeURIComponent(url.pathname);
  } catch {
    res.writeHead(400, HEADERS).end("bad request");
    return;
  }
  if (decodedPath.includes("\0")) { res.writeHead(400, HEADERS).end("bad request"); return; }
  let p = normalize(join(root, decodedPath));
  if (!withinRoot(p)) { res.writeHead(403, HEADERS).end(); return; }
  if (existsSync(p) && statSync(p).isDirectory()) p = join(p, "index.html");
  else if (!existsSync(p) && existsSync(`${p}.html`)) p = `${p}.html`;
  if (!withinRoot(p)) { res.writeHead(403, HEADERS).end(); return; }
  if (!existsSync(p)) {
    if (url.pathname.startsWith("/api/")) {
      res.writeHead(204, HEADERS).end();
      return;
    }
    const nf = join(root, "404.html");
    res.writeHead(404, { ...HEADERS, "content-type": "text/html; charset=utf-8" }).end(existsSync(nf) ? readFileSync(nf) : "not found");
    return;
  }
  res.writeHead(200, { ...HEADERS, "content-type": TYPES[extname(p)] ?? "application/octet-stream" }).end(readFileSync(p));
}).listen(port, "127.0.0.1", () => console.log(`serving ${root} on ${port}`));
