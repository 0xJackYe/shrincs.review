import * as Context from "effect/Context";
import * as Effect from "effect/Effect";
import * as Layer from "effect/Layer";
import * as Result from "effect/Result";
import type { Decision, ResolveDeps, SnapshotPlan } from "./site-snapshot-source.ts";

class SnapshotSource extends Context.Service<
  SnapshotSource,
  {
    fetch: Effect.Effect<string, Error>;
    sleep: (ms: number) => Effect.Effect<void>;
  }
>()("@scripts/SnapshotSource") {}

/** Run one resolution at a time per plan; interruption cancels the in-flight request. */
export function runSnapshotPlan(plan: SnapshotPlan, url: string, deps: ResolveDeps): Promise<Decision> {
  const source = Layer.succeed(SnapshotSource, {
    fetch: Effect.tryPromise({ try: (signal) => deps.fetchText(url, signal), catch: (cause) => cause as Error }),
    sleep: (ms) => Effect.promise(() => deps.sleep(ms)),
  });
  const resolve = Effect.gen(function* () {
    const io = yield* SnapshotSource;
    let step = plan.next();
    while (!step.done) {
      if (step.value) yield* io.sleep(step.value);
      const response = yield* Effect.result(io.fetch);
      step = plan.next(Result.isFailure(response) ? { problem: response.failure.message } : { text: response.success });
    }
    return step.value;
  });
  return Effect.runPromise(resolve.pipe(Effect.provide(source)));
}
