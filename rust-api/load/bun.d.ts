// What these scripts use of Bun; the repository has no types for it.
declare const Bun: {
  serve(o: { port: number; hostname: string; idleTimeout?: number; fetch(r: Request): Response | Promise<Response> }): unknown;
  file(path: string): Blob;
  sleep(ms: number): Promise<void>;
};
