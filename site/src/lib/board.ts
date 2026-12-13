// The task board's view model (UX audit, KICKOFF19 section 5): one column per task state, at most COLUMN_CAP cards
// in a column with a "Show all N" link to the state's facet page, and a one-line stub for a state with no tasks.
// Pure functions over task rows (types only from data.ts), so the cap is unit-tested without loading the repo.
import { TASK_STATES, type SnapshotTaskLive, type TaskState } from "@shrincs/checker";
import type { TaskRow } from "./data.ts";
import { plural } from "./format.ts";

/** Cards shown in one board column before the rest moves behind "Show all N". */
export const COLUMN_CAP = 20;

/**
 * The cap for this build. BOARD_COLUMN_CAP (a whole number above zero) overrides the default; the e2e suite builds
 * a second copy of the board with a cap of 1, because the fixture tree has too few tasks to reach 20.
 */
export function columnCap(env: Record<string, string | undefined> = process.env): number {
  const n = Number(env.BOARD_COLUMN_CAP);
  return Number.isInteger(n) && n > 0 ? n : COLUMN_CAP;
}

export type BoardFacet = "kind" | "track" | "state";
export const BOARD_FACETS: Readonly<Record<BoardFacet, string>> = { kind: "Kind", track: "Track", state: "State" };

/** The facet page that lists every task with this kind, track or state as a table. */
export function facetHref(facet: BoardFacet, value: string): string {
  return `/board/${facet}/${value}/`;
}

/** The tasks a facet page lists, in board order. */
export function facetRows<T extends Pick<TaskRow, "kind" | "track" | "state">>(rows: readonly T[], facet: BoardFacet, value: string): T[] {
  return rows.filter((t) => (facet === "kind" ? t.kind : facet === "track" ? t.track : t.state) === value);
}

export interface BoardColumn<T> {
  state: TaskState;
  /** Every task in this state. */
  total: number;
  /** The cards the board shows: the first `cap` in board order. */
  shown: T[];
  /** Where "Show all N" goes; null when the column shows all of its tasks. */
  moreHref: string | null;
}

/** One column per task state, in protocol order. A state with no tasks comes back with total 0 (the board prints a stub). */
export function boardColumns<T extends Pick<TaskRow, "state">>(rows: readonly T[], cap: number = COLUMN_CAP): BoardColumn<T>[] {
  return TASK_STATES.map((state) => {
    const list = rows.filter((r) => r.state === state);
    return { state, total: list.length, shown: list.slice(0, cap), moreHref: list.length > cap ? facetHref("state", state) : null };
  });
}

export interface BoardTotals {
  tasks: number;
  /** Concurrent leases the tasks allow in total. */
  slots: number;
  /** Slots under an active lease. */
  leased: number;
  /** Slots whose work was handed in. */
  fulfilled: number;
}

export function boardTotals(rows: readonly Pick<TaskRow, "slots" | "active" | "fulfilled">[]): BoardTotals {
  return rows.reduce((s, r) => ({ tasks: s.tasks + 1, slots: s.slots + r.slots, leased: s.leased + r.active, fulfilled: s.fulfilled + r.fulfilled }),
    { tasks: 0, slots: 0, leased: 0, fulfilled: 0 });
}

/** The task API's value for a task without a slot limit (api/src/tasks.ts, UNBOUNDED). */
const NO_LIMIT = 0;

/** "1 of 3 slots leased", with ", 1 fulfilled" when some of the work is already in. A task without a slot limit says so. */
export function slotText(t: Pick<TaskRow, "slots" | "active" | "fulfilled">): string {
  const done = t.fulfilled > 0 ? `, ${t.fulfilled} fulfilled` : "";
  return t.slots === NO_LIMIT ? `${t.active} leased${done}, no slot limit` : `${t.active} of ${plural(t.slots, "slot")} leased${done}`;
}

/**
 * The board row of a task that has no task file in the repo and is known only from the API snapshot (a generated
 * review round, for example). The snapshot carries such a task's title, kind and minimum tier (issue 6058). An older
 * snapshot does not: the row then shows the ID as its title, and an empty `min_tier` means "not known", so the board
 * never claims T1 for a task whose tier it was not told.
 */
export function liveTaskRow(t: SnapshotTaskLive): TaskRow {
  return {
    id: t.id, title: t.title ?? t.id, kind: t.kind ?? (t.id.startsWith("FND-") ? "finding-review" : "unknown"), track: t.skill_track ?? "general",
    min_tier: t.min_tier ?? "", slots: t.slots, active: t.active, fulfilled: t.fulfilled, state: t.state, holders: t.holders ?? [],
    targets: t.targets ?? (t.id.startsWith("FND-") ? [t.id] : []), priority: t.priority ?? 0, live: true,
  };
}
