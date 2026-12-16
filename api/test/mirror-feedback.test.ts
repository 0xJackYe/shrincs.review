import { describe, expect, it } from "vitest";
import { buildJob } from "../src/autoreview.ts";
import { workPacket } from "../src/leases.ts";
import {
  mirrorLearningIndex,
  mirrorSnapshotData,
  mirrorViewForFinding,
  recordMirrorFeedback,
  recordMirrorPublished,
} from "../src/mirror-feedback.ts";
import { handleEvent } from "../src/ops.ts";
import { FIXTURE, makeEnv } from "./helpers.ts";

describe("clean GitHub mirror publications & three-tier maintainer feedback loop", () => {
  it("records mirror publications, enforces three-tier final say, auto-triggers second-look with integrated feedback, and feeds swarm consumers", () => {
    const env = makeEnv({ root: FIXTURE });
    const ctx = env.ctx;
    const findingId = ctx.repo!.findings[0]!.finding.data.id;

    // 1. Record mirror publication via internal event path.
    const pubRes = handleEvent(
      ctx,
      {
        type: "mirror.published",
        finding_id: findingId,
        mirror_key: "libshrincs",
        mirror_repo: "shrincsnet/review-libshrincs",
        kind: "issue",
        github_number: 17,
        github_url: "https://github.com/shrincsnet/review-libshrincs/issues/17",
        pinned_commit: "e33b4a62a686330f68b043e1c75ff70deeb8db71",
        state: "open",
      },
      "req-pub-1",
    );
    expect(pubRes.recorded).toBe(true);

    // 2. Community user tries to label `invalid`: stored safely, cannot classify or trigger second-look.
    const commRes = recordMirrorFeedback(
      ctx,
      {
        finding_id: findingId,
        mirror_key: "libshrincs",
        mirror_repo: "shrincsnet/review-libshrincs",
        github_number: 17,
        github_event_id: "evt-comm-1",
        actor_github_id: 91003,
        actor_login: "random-user",
        repo_permission: "read",
        labels: ["invalid"],
        body: "Looks wrong to me",
      },
      "req-fb-1",
    );
    expect(commRes.actor_tier).toBe("community");
    expect(commRes.authoritative).toBe(false);
    expect(commRes.usefulness).toBeNull();
    expect(commRes.second_look_task).toBeNull();

    // 3. Trusted collaborator (`triage` permission) marks `useful`: sets provisional suggestion (authoritative=false).
    const trustedRes = recordMirrorFeedback(
      ctx,
      {
        finding_id: findingId,
        mirror_key: "libshrincs",
        mirror_repo: "shrincsnet/review-libshrincs",
        github_number: 17,
        github_event_id: "evt-trusted-1",
        actor_github_id: 91002,
        actor_login: "trusted-rev",
        repo_permission: "triage",
        labels: ["useful"],
        body: "Reproduced locally on pinned commit.",
      },
      "req-fb-2",
    );
    expect(trustedRes.actor_tier).toBe("trusted");
    expect(trustedRes.authoritative).toBe(false);
    expect(trustedRes.usefulness).toBe("useful");
    expect(mirrorViewForFinding(ctx, findingId).classification).toMatchObject({
      authoritative: false,
      actor_tier: "trusted",
      usefulness: "useful",
    });

    // 4. Upstream maintainer (`maintain` permission) flags `intended-behavior`: takes final say AND auto-triggers second-look!
    const maintRes = handleEvent(
      ctx,
      {
        type: "mirror.feedback",
        finding_id: findingId,
        mirror_key: "libshrincs",
        mirror_repo: "shrincsnet/review-libshrincs",
        github_number: 17,
        github_event_id: "evt-maint-1",
        actor_github_id: 91001,
        actor_login: "upstream-maint",
        repo_permission: "maintain",
        labels: ["intended-behavior"],
        body: "This branch intentionally rejects trailing bytes per section 4.2.",
      },
      "req-fb-3",
    );
    expect(maintRes.actor_tier).toBe("upstream_maintainer");
    expect(maintRes.authoritative).toBe(true);
    expect(maintRes.disposition).toBe("intended-behavior");
    expect(typeof maintRes.second_look_task).toBe("string");
    const secondLookTaskId = maintRes.second_look_task as string;

    // 5. A later trusted comment suggesting `useful` CANNOT overwrite the authoritative maintainer classification!
    const laterTrusted = recordMirrorFeedback(
      ctx,
      {
        finding_id: findingId,
        mirror_key: "libshrincs",
        mirror_repo: "shrincsnet/review-libshrincs",
        github_number: 17,
        github_event_id: "evt-trusted-2",
        actor_github_id: 91002,
        actor_login: "trusted-rev",
        repo_permission: "triage",
        labels: ["useful"],
        body: "Still think it is worth checking.",
      },
      "req-fb-4",
    );
    expect(laterTrusted.classification).toMatchObject({
      authoritative: true,
      actor_login: "upstream-maint",
      disposition: "intended-behavior",
      usefulness: "not-useful",
    });

    // 6. Idempotent retry on duplicate github_event_id does not duplicate rows.
    const dup = recordMirrorFeedback(
      ctx,
      {
        finding_id: findingId,
        mirror_key: "libshrincs",
        mirror_repo: "shrincsnet/review-libshrincs",
        github_number: 17,
        github_event_id: "evt-maint-1",
        actor_github_id: 91001,
        actor_login: "upstream-maint",
        repo_permission: "maintain",
        labels: ["intended-behavior"],
        body: "Duplicate delivery",
      },
      "req-fb-dup",
    );
    expect(dup.duplicate).toBe(true);

    // 7. Snapshot export, learning index, auto-review job, and second-look workPacket all carry the enveloped feedback!
    const snap = mirrorSnapshotData(ctx);
    expect(snap.publications).toHaveLength(1);
    expect(snap.feedback).toHaveLength(4);
    expect(snap.feedback[0]!.body?._untrusted).toBe(true);

    const learning = mirrorLearningIndex(ctx);
    expect(learning.byFinding.get(findingId)?.disposition).toBe("intended-behavior");
    expect(learning.utilityByPinKey.get("libshrincs")).toEqual({ useful: 0, not_useful: 1, needs_info: 0 });

    const job = buildJob(
      ctx,
      {
        id: "ARJ-000001",
        kind: "finding",
        object: findingId,
        content_hash: "abc",
        state: "queued",
        reserved_micros: 0,
        actual_micros: 0,
        day: "2026-12-16",
        month: "2026-12",
        error: null,
        created_at: "2026-12-16T15:00:00Z",
        updated_at: "2026-12-16T15:00:00Z",
        attempts: 0,
        finding_hash: null,
      },
      1_000_000,
    );
    expect(job.mirror_feedback?.length).toBe(4);
    expect(job.mirror_feedback?.some((m) => m.actor_login === "upstream-maint" && m.text?._untrusted === true)).toBe(true);

    // Verify workPacket for the newly spawned second-look task includes maintainer feedback!
    const pkt = workPacket(ctx, {
      id: "LSE-999001",
      task: secondLookTaskId,
      slot: 1,
      kind: "finding-review",
      holder: 91002,
      agent: "test/model",
      issued_at: "2026-12-16T15:00:00Z",
      last_heartbeat_at: "2026-12-16T15:00:00Z",
      expires_at: "2026-12-16T16:00:00Z",
      hard_deadline: "2026-12-16T20:00:00Z",
      extensions_used: 0,
      points_locked: null,
      state: "active",
      release_reason: null,
      ended_at: null,
      hb_seq: 0,
      ext_seq: 0,
      last_checkpoint_at: "2026-12-16T15:00:00Z",
      reassigned_at: null,
      public_reason: null,
      exclusive: 0,
      picked: 0,
    }) as { subject?: { mirror_feedback?: { classification?: { disposition?: string } } } };
    expect(pkt.subject?.mirror_feedback?.classification?.disposition).toBe("intended-behavior");
  });

  it("refuses mirror publications outside shrincsnet/ (Protocol F4)", () => {
    const env = makeEnv({ root: FIXTURE });
    expect(() =>
      recordMirrorPublished(
        env.ctx,
        {
          finding_id: "FND-000001",
          mirror_key: "libshrincs",
          mirror_repo: "SHRINCS/libshrincs",
          kind: "issue",
          github_number: 1,
          github_url: "https://github.com/SHRINCS/libshrincs/issues/1",
          pinned_commit: "e33b4a62a686330f68b043e1c75ff70deeb8db71",
          state: "open",
        },
        "req-bad",
      ),
    ).toThrow(/shrincsnet/);
  });
});
