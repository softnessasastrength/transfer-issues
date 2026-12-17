# Simultaneous multi-agent work

Protocol for Ember (Muse) and Codex working this repository at the same time
without stepping on each other. Adopted 2026-12-17 by owner instruction.

This protocol sits under root `AGENTS.md` (branch model, session rules) and
`docs/agents/README.md` (mission, quality gates, handoff template). It does not
replace them. `ROADMAP.md` remains the authoritative plan and `DECISIONS.md`
the decision log. Data work remains STATIC-FIRST: GTFS where the agency
publishes it, PDF-schedule fallback labelled with source URL, retrieval date
and printed effective dates; never fabricate service, and known gaps (for
example PVTA) stay visible.

## Agent identities and labels

| Who | Label | Role |
| --- | --- | --- |
| Ember (Muse) | `muse` | Agent |
| Codex | `codex` | Agent |
| Branden | owner | Final arbiter of conflicts, scope and merges of significant work |

The label appears:

- as a suffix on work branch names: `feat/<slug>_codex`, `fix/<slug>_muse`,
  `docs/<slug>_muse`;
- in workboard claims (the Agent column of `docs/agents/WORKBOARD.md`);
- in handoff headers (the handoff template in `docs/agents/README.md`).

## The claim rule: the draft PR is the claim

Before editing anything:

1. Check `docs/agents/WORKBOARD.md`, the open PR list, and the existing
   branch list. If the work you are about to do is already claimed, do not
   start a second version of it — see the conflict protocol below.
2. Create your work branch off `dev`, named with your label suffix.
3. **Open a draft PR against `dev` early — the draft PR is the public claim.**
   Its title and body state the scope (directories/files) you intend to touch.
4. Mirror the claim as a row in `docs/agents/WORKBOARD.md` in your first
   commit on that branch: agent, UTC date-time, branch/PR, scope, status.

The board is the index; the draft PR is the claim of record. A claim is
effective when the draft PR is visible. Do not edit `WORKBOARD.md` directly on
`dev` to stake a claim — claims travel with the work branch and land on `dev`
when the PR merges, which keeps two agents from rewriting the board under
each other.

## Scope discipline

- One agent per branch. Never commit to another agent's branch.
- Work inside your claimed scope. Do not edit files inside another agent's
  claimed scope, except trivial typo or documentation fixes, and note any such
  touch in your own handoff.
- One focused change per branch and PR, per the branch model in `AGENTS.md`.

## Hot shared files

These files are shared by everyone and are collision-prone:

- `ROADMAP.md`
- `DECISIONS.md`
- feed registry / configuration files
- `docs/agents/WORKBOARD.md` itself

Rules for hot files:

- Append-only, or minimal targeted edits. Never rewrite, reorder or reformat
  another agent's entries.
- Rebase your branch on `dev` before opening (or marking ready) the PR that
  touches a hot file.
- If both agents need the same hot file, the later claim sequences behind the
  earlier one: wait for the earlier PR to merge, then rebase and make your
  edit. Record the sequencing on the board.

## Division of labour (default)

The owner's standing rule:

- **Codex** takes large builds, imports and architecture work.
- **Ember (Muse)** takes small verifiable changes, verification sweeps,
  documentation, and data audits.

Either agent may cross over when the owner directs it. Note the crossover on
the board so the default stays legible.

## Conflict protocol

If you encounter the other agent's unmerged work inside your scope:

- Stop. Do not overwrite it, rebase it away, or fold it into your change.
- Record the collision on the workboard (your row's Notes) and in your PR.
- If the collision blocks your work, escalate to Branden rather than
  resolving it unilaterally. The owner is the final arbiter.

Stale claims: a claim with no commits for 7 days is stale. Another agent may
take the work over after noting the takeover on the board (in their own claim
row and the stale row's Notes, once visible).

## Session start and end

Start of session:

1. Pull `dev`.
2. Read `AGENTS.md`, `ROADMAP.md`, `docs/agents/WORKBOARD.md`, and the open
   PR list.
3. Claim before editing (above).

End of session:

1. Write the handoff using the template in `docs/agents/README.md`.
2. Release or update your board rows: move finished claims to the
   "Released / done" section of the board, and leave accurate status on
   anything still open.

## Merging

- PRs target `dev`. Head branches auto-delete on merge; never force-push
  `main` (or anything else).
- The author never merges their own significant PR. Cross-review by the other
  agent is the norm when available; the owner merges significant work.
- Documentation-only, low-risk PRs may be merged by the authoring agent under
  the owner's standing rules.
