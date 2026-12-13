// Pin citation checks (02 §7.1, §7.4; REQ-1104).
import type { RepoIndex } from "./graph.ts";
import { PIN_ID } from "./ids.ts";
import { err, flag, type Issue } from "./issues.ts";
import type { PinFrontMatter, RepoContent } from "./model.ts";

/**
 * Every `pins[]` entry must name a pin in the node's own baseline, a path the pin file lists,
 * and (when given) the blob the pin file records for that path. Permalinks must use the pin's commit.
 */
export function checkPinCitations(repo: RepoContent, index: RepoIndex): Issue[] {
  const issues: Issue[] = [];
  const pins = new Map<string, PinFrontMatter>(repo.pins.map((p) => [p.data.id, p.data]));
  for (const n of index.nodes.values()) {
    if (n.type === "baseline-pin") continue;
    const baseline = typeof n.data.baseline === "string" ? n.data.baseline : undefined;
    n.pins.forEach((ref, i) => {
      const where = `pins[${i}] (${String(ref.pin)})`;
      if (typeof ref.pin !== "string") return; // schema reports it
      const m = PIN_ID.exec(ref.pin);
      const pin = pins.get(ref.pin);
      if (!pin) {
        issues.push(err(n.path, "pin.unknown", `${where}: no such pin file in baseline/`));
        return;
      }
      if (m && baseline && m[1] !== baseline) {
        issues.push(err(n.path, "pin.baseline-mismatch", `${where}: pin belongs to ${m[1]}, but the node's baseline is ${baseline} (02 §7.4)`));
      }
      const paths = pin.paths && typeof pin.paths === "object" ? pin.paths : {};
      if (typeof ref.path === "string" && Object.keys(paths).length > 0) {
        const exact = Object.hasOwn(paths, ref.path) ? paths[ref.path] : undefined;
        // Directory entries (`dir/`, value `unverified`) cover every path below them.
        const dir = Object.keys(paths).find((k) => k.endsWith("/") && ref.path.startsWith(k));
        const recorded = exact ?? (dir && Object.hasOwn(paths, dir) ? paths[dir] : undefined);
        if (recorded === undefined) {
          issues.push(err(n.path, "pin.path-unknown", `${where}: path ${ref.path} is not listed in ${ref.pin}`));
        } else if (recorded === "unverified") {
          if (ref.blob !== undefined) issues.push(flag(n.path, "pin.blob-unverified", `${where}: ${ref.pin} records no verified blob for ${ref.path}, so blob ${ref.blob} cannot be checked`));
        } else if (ref.blob !== undefined && ref.blob !== recorded) {
          issues.push(err(n.path, "pin.blob-mismatch", `${where}: blob ${ref.blob} does not match ${recorded} recorded in ${ref.pin} (02 §7.4)`));
        }
      } else if (ref.blob !== undefined && typeof ref.path === "string") {
        issues.push(err(n.path, "pin.path-unknown", `${where}: ${ref.pin} lists no paths, so blob ${ref.blob} cannot be verified`));
      }
      if (typeof ref.permalink === "string" && /^https:\/\/github\.com\/[^/]+\/[^/]+\/(?:blob|tree)\//.test(ref.permalink)) {
        if (typeof pin.commit === "string" && !ref.permalink.includes(`/${pin.commit}/`)) {
          issues.push(err(n.path, "pin.permalink-commit", `${where}: permalink must be pinned to commit ${pin.commit}`));
        }
      }
    });
  }
  return issues;
}

/** `baseline/CURRENT` must name a baseline that has pin files (REQ-1104), once any pins exist. */
export function checkBaselineCurrent(repo: RepoContent): Issue[] {
  if (!/^R\d+$/.test(repo.baselineCurrent)) return [err("baseline/CURRENT", "baseline.current", `"${repo.baselineCurrent}" is not a baseline ID`)];
  if (repo.pins.length === 0) return [];
  if (!repo.pins.some((p) => p.data.baseline === repo.baselineCurrent)) {
    return [err("baseline/CURRENT", "baseline.current", `baseline ${repo.baselineCurrent} has no pin files`)];
  }
  return [];
}
