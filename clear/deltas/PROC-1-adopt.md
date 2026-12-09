---
kind: process
ticket: PROC-1
approved_by: Naim Choudhry, 9 December 2026
---
Why: CLEAR-Principles is a new repository that publishes the CLEAR overview and reference, and the owner asked for
it to follow CLEAR 1.3 from its first file.

What this adds:
- `clear/` with the rules, role files, environment facts, tiers, models and dependency policy, and the `clear`
  command (0.3.0, from CLEARView's 0.2.0: the evidence is Python `unittest` instead of Swift Testing, units are
  plain folders with no package file, published pages are content and carry no tags, and the auditor's sandbox
  gets stub pages and a stub sync command).
- One unit, `units/site/`, with a contract, the sync command, the published folder and an audit folder.
- AGENTS.md and CLAUDE.md, each pointing every agent tool at `clear/rules.md`, and CODEOWNERS.
- `.github/workflows/site.yml`: the evidence on every push and pull request, `clear check-pr` on pull requests,
  and a deployment to GitHub Pages that needs the evidence to pass and the repository to be public.
- The day-one minimum: ignore rules before any file, `.githooks/prepare-commit-msg` for role trailers, role
  settings per worktree (`extensions.worktreeConfig`), and a local `clear check-pr`.

Known gaps, accepted for now (one-person team, Tier 3 only):
- The process files were written by an agent at the owner's request, in a checkout whose role is `person`. The
  owner's approval of this delta is pending.
- Builder and auditor are different models from the same vendor. CLEAR prefers another vendor.
- CI runs the evidence but doesn't sign or write reports. Reports on `clear-records` are written locally by
  `clear/bin/clear report` and are unsigned. The auditor's evidence phase runs in an exported sandbox with stubs;
  the backward check is a fresh sub-agent session. Isolation is a convention, not a boundary.
- No auditor qualification set yet (`clear/qualification/`), so the auditor's catch rate is unmeasured.
- No signing identities per role, no branch protection and no merge queue; the role is recorded in commit
  trailers only. Branch protection can't be required on a private repository on the owner's plan.
- `clear/approvals` runs in report-only mode until the owner has recorded the first approvals.
- The published pages are copies of working files kept outside the repository, so the repository can't show that
  a published page matches its working copy. `sync.py` is the only way in, and its evidence pins down what it
  changes.
