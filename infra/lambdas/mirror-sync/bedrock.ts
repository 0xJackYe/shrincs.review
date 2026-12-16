/**
 * Thin AWS Bedrock Converse API client for the curated mirror proposal & patch-writer pipeline.
 * Lives under `infra/lambdas/` so `@aws-sdk/client-bedrock-runtime` resolves from workspace dependencies.
 */
import { BedrockRuntimeClient, ConverseCommand } from "@aws-sdk/client-bedrock-runtime";
import type { LlmCompleteFn } from "../../mirror-patcher/src/types.ts";

export function makeBedrockConverseComplete(opts: {
  region?: string;
  modelId?: string;
} = {}): LlmCompleteFn {
  const client = new BedrockRuntimeClient({ region: opts.region ?? process.env.AWS_REGION ?? "us-east-1" });
  const modelId = opts.modelId ?? process.env.MIRROR_PROPOSAL_MODEL ?? "us.anthropic.claude-sonnet-5-5";

  return async ({ system, prompt, maxTokens = 6000 }) => {
    let lastErr: unknown;
    for (let attempt = 0; attempt < 4; attempt++) {
      try {
        const res = await client.send(
          new ConverseCommand({
            modelId,
            system: [{ text: system }],
            messages: [{ role: "user", content: [{ text: prompt }] }],
            inferenceConfig: {
              maxTokens,
            },
          }),
        );
        const blocks = res.output?.message?.content ?? [];
        const text = blocks
          .map((b) => ("text" in b && typeof b.text === "string" ? b.text : ""))
          .join("\n")
          .trim();
        if (!text) throw new Error(`Bedrock ${modelId} returned empty response`);
        return text;
      } catch (err) {
        lastErr = err;
        const msg = err instanceof Error ? err.message : String(err);
        const retryable = /throttl|rate|timeout|503|500|ServiceUnavailable|TooManyRequests/i.test(msg);
        if (!retryable || attempt === 3) throw err;
        await new Promise((r) => setTimeout(r, 1500 * (attempt + 1)));
      }
    }
    throw lastErr instanceof Error ? lastErr : new Error(String(lastErr));
  };
}
