# 1004 — Quotation detection and points arithmetic

Status: ACCEPTED (owner, 2026-12-10)
Date: 2026-12-10
Spec references: 01 REQ-314, REQ-1106, §9.1, §9.2, REQ-906, REQ-907, REQ-909; 02 §3.3; policy/quotes.yaml, policy/points.yaml

## Quotes
- A quote is a blockquote whose last paragraph is a Template A ("Quoted from …") or Template B ("… licensed under CC BY 4.0 …") attribution, or a blockquote / fenced code block followed (at most one blank line later) by such a line.
- License class: Template B → CC-BY-4.0. Template A → the license of the pin whose `commit` starts with the cited SHA; failing that, the license named in the template; "no license stated" → `none`.
- Licenses not listed in `policy/quotes.yaml` (for example MIT or Apache-2.0 implementations) fall into the strictest class (50/150 words). Conservative; a policy PR can add them to `permissive`.
- Words: whitespace tokens containing a letter or digit; hex tokens of 8+ digits do not count (REQ-314 V-own/V-neg bytes).
- Blockquotes without attribution longer than the strictest per-quote limit are flagged (`quote.unattributed`), not rejected.

## Points
- Splits round each share half-even, then assign any residue ±1 centipoint by largest remainder (ties: earlier author), so parts always sum to the total (REQ-906 never raises it).
- Refuter pool = `min(|penalty|, Q(claimed) × base_refute_rate)`, split equally; shares withheld by the pair cap or a link are not redistributed (sum stays ≤ 0).
- Pair cap and linked-people checks key on the finder (`authors[0]`) for the cap and on any author for links.
- Duplicate spam penalty goes to the finder only, when their prior non-corroborating duplicates in 30 days ≥ `duplicate_free_count_30d`; corroboration = created within 24 h of the canonical finding.
- Reconciliation appends a take-back of the posted sum per (person, event, subject) plus a fresh entry, never editing history. The take-back is a `reversal` when the outcome no longer stands and a `reconcile-adjust` when only the amount changed (ADR 4004 amendment of 2026-12-12).
