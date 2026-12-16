// What the scripts here share. Each is started by main.rs as `bun <script>.ts OUT COUNT SEED CONTENT`: it writes COUNT random inputs
// and what `checker/` makes of them to OUT, one JSON line each. CONTENT is a content tree to take records from.
import { createWriteStream } from "node:fs";

export const [OUT, COUNT, SEED, CONTENT] = [process.argv[2]!, Number(process.argv[3]), Number(process.argv[4]), process.argv[5]!];

/** The checkout, with a slash at its end. */
export const ROOT = new URL("../../../", import.meta.url).pathname;

// The TypeScript side runs in production under this version. Another may read dates, numbers or Unicode differently.
if (process.versions.bun !== "1.4.5") throw new Error(`run this with Bun 1.4.5, not ${process.versions.bun}`);

let seed = SEED;
/** A number from 0 to 1 (mulberry32). */
export const rnd = (): number => {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
/** Starts the numbers again. What comes before may have used as many as the content has records, and that changes with every merge. */
export const reseed = (): void => { seed = SEED; };
export const int = (n: number): number => Math.floor(rnd() * n);
export const pick = <T>(a: readonly T[]): T => a[int(a.length)]!;
/** True with probability `x`. */
export const p = (x: number): boolean => rnd() < x;

const file = createWriteStream(OUT);
export const write = (value: unknown): void => void file.write(`${JSON.stringify(value)}\n`);
export const finish = async (): Promise<never> => {
  file.end();
  await new Promise<void>((ok) => file.on("finish", () => ok()));
  process.exit(0);
};
