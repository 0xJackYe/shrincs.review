// The merge-train checker (ADR 5098), bundled as app/checker.js and run by shrincs-train-checker.service as
// shrincs-validate with no network. It listens on CHECKER_SOCKET and runs, for one batch tree at a time, exactly the
// record-group checks of ci.yml. It accepts only trees under WORK_DIR and a context file next to them.
import { chmodSync, existsSync, rmSync, statSync } from "node:fs";
import { createServer } from "node:net";
import { dirname, resolve } from "node:path";
import { runRecordGroupChecks } from "./checks.ts";

export function checkRequest(raw: string, workDir: string): { tree: string; context: string | null } {
  const r = JSON.parse(raw) as { tree?: unknown; context?: unknown };
  const root = resolve(workDir);
  if (typeof r.tree !== "string") throw new Error("tree must be a path");
  const tree = resolve(r.tree);
  if (dirname(tree) !== root || !/^batch-[0-9a-f]{12}$/.test(tree.slice(root.length + 1))) throw new Error("tree must be WORK_DIR/batch-<sha12>");
  if (!existsSync(tree) || !statSync(tree).isDirectory()) throw new Error("tree does not exist");
  let context: string | null = null;
  if (r.context !== null && r.context !== undefined) {
    if (typeof r.context !== "string" || resolve(r.context) !== resolve(root, "implementer-context.json")) throw new Error("context must be WORK_DIR/implementer-context.json");
    context = resolve(r.context);
  }
  return { tree, context };
}

export function serve(socket: string, workDir: string, env: Record<string, string>): void {
  if (existsSync(socket)) rmSync(socket);
  let busy = false;
  const server = createServer((c) => {
    let buf = "";
    c.on("data", async (d) => {
      buf += d.toString("utf8");
      const nl = buf.indexOf("\n");
      if (nl < 0) return;
      const line = buf.slice(0, nl);
      buf = "";
      if (busy) return void c.end(JSON.stringify({ error: "busy" }) + "\n");
      busy = true;
      try {
        const req = checkRequest(line, workDir);
        const result = await runRecordGroupChecks(req.tree, env, req.context);
        c.end(JSON.stringify(result) + "\n");
      } catch (e) {
        c.end(JSON.stringify({ error: (e as Error).message.slice(0, 300) }) + "\n");
      } finally {
        busy = false;
      }
    });
  });
  server.listen(socket, () => {
    chmodSync(socket, 0o660);
    console.log(JSON.stringify({ level: "info", msg: "checker.listening" }));
  });
}

if (process.argv[1] && /(?:checker-main\.ts|checker\.js)$/.test(process.argv[1])) {
  const socket = process.env.CHECKER_SOCKET;
  const work = process.env.WORK_DIR;
  if (!socket || !work) throw new Error("CHECKER_SOCKET and WORK_DIR are required");
  serve(socket, work, process.env as Record<string, string>);
}
