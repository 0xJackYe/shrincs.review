// A seeded random source for the fuzz files.
export function source(seed: number) {
  // mulberry32: a plain multiplication loses bits above 2^53, and the sequence soon repeats.
  let s = (seed * 7919 + 17) | 0;
  const rnd = () => {
    s = (s + 0x6d2b79f5) | 0;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  for (let i = 0; i < 5; i++) rnd();
  return {
    rnd,
    chance: (p: number) => rnd() < p,
    int: (n: number) => Math.floor(rnd() * n),
    pick: <T>(a: readonly T[]): T => a[Math.floor(rnd() * a.length)]!,
    some: <T>(a: readonly T[], p = 0.5): T[] => a.filter(() => rnd() < p),
    list: <T>(n: number, f: (i: number) => T): T[] => Array.from({ length: Math.floor(rnd() * (n + 1)) }, (_, i) => f(i)),
  };
}
