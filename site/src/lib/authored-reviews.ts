import type { ReviewFrontMatter } from "@shrincs/checker";
import { repo } from "./data.ts";

// Contributor totals count authored records. The reviewer leaderboard separately compares finding verdicts.
interface AuthoredReview {
  review: ReviewFrontMatter;
  finding: string | null;
}
const reviewsByAuthor = new Map<number, AuthoredReview[]>();
function noteReview(review: ReviewFrontMatter, finding: string | null) {
  for (const author of new Set(review.authors ?? [])) {
    const list = reviewsByAuthor.get(author) ?? [];
    list.push({ review, finding });
    reviewsByAuthor.set(author, list);
  }
}
for (const b of repo.findings) for (const r of b.reviews) noteReview(r.data, b.finding.data.id);
for (const r of repo.reviews) noteReview(r.data, null);
export function reviewsBy(id: number): readonly AuthoredReview[] {
  return reviewsByAuthor.get(id) ?? [];
}
