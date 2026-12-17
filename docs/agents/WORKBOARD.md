# Workboard

Live index of who is working on what, so Ember (Muse) and Codex can work
this repository at the same time. The protocol is in
`docs/agents/CONCURRENCY.md`.

**How to claim:** the draft PR is the claim — open a draft PR against `dev`
early, then mirror the claim as a row below in your first commit on your work
branch. Check this board, the open PR list, and the branch list before
starting. At session end, move your finished rows to "Released / done".

## Active claims

| Status | Agent | Since (UTC) | Branch / PR | Scope | Notes |
| --- | --- | --- | --- | --- | --- |
| EXAMPLE | muse | 2026-01-01 00:00 | `docs/example-slug_muse` / PR #000 | `docs/agents/` | Example row — replace with real claims. |
| Active | muse | 2026-12-17 | `docs/agent-concurrency_muse` | `AGENTS.md`, `CLAUDE.md`, `docs/agents/CONCURRENCY.md`, `docs/agents/WORKBOARD.md` | The coordination layer itself (CONCURRENCY.md + this board). Row moves to Released when the PR merges. |

## Released / done

| Agent | Branch / PR | Scope | Outcome |
| --- | --- | --- | --- |
| codex | `feat/ct-rail-transfers` / #121 | Python routing and fares | Merged to dev during CI. |
| codex | `fix/android-ct-first-boarding` / #122 | Android buffer parity, Connecticut replay and documentation | Review pending. Independent overlap with stale #118 (2026-11-26), compare before merging. #119 registry changes remain separate. |

### Agent handoff — 2026-12-17

- Branch / PR — Codex #121 and #122 above. Branches were started before the new naming instructions were read.
- Scope and authorization — user requested Atlas recovery, CT schedule validation, Android build and review.
- Files changed — Python routing, server and fares, Kotlin OfflineRouter, regression tests, coverage, decisions and roadmap.
- Results — [run 50105674992](https://github.com/softnessasastrength/transfer-issues/actions/runs/50105674992) passed Python and Android JVM checks and produced the debug APK. Local six-case replay passed.
- Untested — device installation, airplane mode, station accessibility and real-time transfers.
- Sources — see the December checkpoint in REGIONAL_COVERAGE.md for hashes, times and UConn/WRTD gaps.
- Blockers and next step — compare #118 with #122 before integration. Test the debug APK with user-selected packs on device.
