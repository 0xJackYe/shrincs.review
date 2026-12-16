// Contract test: TaskApiClient.approverInvolvement / reassignableLeases / postEvent with the recorded answers of the Task API.
import { describe, expect, it } from "vitest";
import type { ExecutionAttestedPayload } from "../result-collector/ports.ts";
import { recordedTaskApi } from "./recorded-task-api.ts";

describe("TaskApiClient against the Task API", () => {
  it("approverInvolvement returns tier and involvement", async () => {
    const r = await recordedTaskApi("involvement").approverInvolvement({ pr: 5, author: 901, approvers: [901, 902] });
    expect(r.approvers.map((x) => [x.user_id, x.involved])).toEqual([[901, true], [902, false]]);
  });

  it("allReassignableLeases walks every page", async () => {
    const ids = ["LSE-000001", "LSE-000002", "LSE-000003"];
    const api = recordedTaskApi("reassignable");
    const first = await api.reassignableLeases({ limit: 2 });
    expect(first.next_after).toBe(ids[1]);
    expect((await api.allReassignableLeases({ limit: 1 })).map((l) => l.id)).toEqual(ids);
  });

  it("the runner's result is recorded: a timeout has no toolchain, no log and an empty check_url", async () => {
    const event: ExecutionAttestedPayload = {
      type: "execution.attested", delivery_key: "exec-job-1", object: "FND-000002", content_hash: "a".repeat(64), job_type: "lean-build", status: "timeout",
      exit_code: -1, duration_s: 0, toolchain_digest: null, log_excerpt: "", check_url: "", at: "2026-12-10T12:00:00Z",
    };
    const r = await recordedTaskApi("attestation").postEvent({ ...event }, event.delivery_key);
    expect(r.result).toMatchObject({ recorded: true, duplicate: false, object: "FND-000002", status: "timeout", mode: "quarantine" });
  });
});
