# Security Policy

## Where to send a report

| What you found | Where to report it | Visibility |
|---|---|---|
| A bug or cryptographic concern in **SHRINCS** (the spec, a pinned library, a proof, or an analysis) | Submit a regular public finding or open a question in Discussions | **Public immediately.** We do not embargo or hold private channels for SHRINCS findings—everyone sees the same data at the same time. |
| A security vulnerability in the **shrincs.review platform itself** (website, API, CI runners, GitHub Apps, or AWS infrastructure) | Use **GitHub Private Vulnerability Reporting** ("Security" tab → "Report a vulnerability") | Kept private while we fix it, then disclosed publicly within **30 days**. |

Private Vulnerability Reporting is **only** for vulnerabilities in `shrincs.review`'s own infrastructure. SHRINCS
reports sent there are closed with a reminder to file them publicly. Unrelated zero-day bugs in third-party software
(operating systems, compilers, proof assistants, or generic dependencies) are out of scope—please report them directly
to their own maintainers rather than posting them here.

## How we handle platform security reports

1. Acknowledge your report within a few days.
2. Ship a fix and rotate any affected credentials.
3. Publish a public summary (what happened, impact, and fix) as soon as the fix is live, and always within 30 days.

## Recognition and credit

Accepted platform security reports submitted through Private Vulnerability Reporting earn contributor credit once the
fix and advisory are published. (Bugs posted in public issues or pull requests are not eligible, and SHRINCS findings
are credited through normal peer review.)

Maintainers grade accepted platform security reports by real-world impact:

| Grade | Impact | Credit |
|---|---|---:|
| `critical` | Write access to repository/infrastructure/secrets/signing keys, authentication bypass, or arbitrary code execution on platform hosts | 5 pts |
| `high` | Impersonating another user, tampering with credit or review outcomes, or reading secrets | 3 pts |
| `medium` | Limited unauthorized writes, meaningful quota/rate-limit bypass, or stored XSS on the website | 2 pts |
| `low` | Hard-to-reach issues with minor impact, or leaking non-secret internals | 1 pt |
| `info` | Constructive hardening suggestions without demonstrated exploitability | 0.25 pt |

- **First reporter wins:** Only the first report of an issue is credited.
- **Credited after disclosure:** Credit is recorded in [governance/bug-credits.yaml](governance/bug-credits.yaml) under the published advisory ID (`GHSA-...`) once the fix ships.
- **No weekly cap:** Platform security credits are not capped by the weekly limit on regular bug reports.
- **Test safely:** Follow the rules in [AGENTS.md](AGENTS.md#hard-rules)—no denial of service, no accessing or modifying other people's data beyond proving the bug, and never include live tokens, passwords, or keys in a report.

## Safety reminders

- Credentials and secrets protect write access to the platform; review findings themselves are always public.
- Never send us tokens, cookies, passwords, or private keys.
- Never run untrusted contributor reproducers directly on your personal machine; rely on isolated sandbox runner logs.
