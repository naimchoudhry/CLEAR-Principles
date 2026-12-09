# CLEAR rules for CLEAR-Principles

This repository publishes the CLEAR overview and reference as a website, and follows CLEAR 0.3 itself
(Clause-anchored contracts, Ledgered change, Explicit local units, Audited independently, Regenerable not
repaired). Every agent except the auditor follows this file. The auditor follows only its role file in
`clear/roles/`, plus the platform facts in `clear/environment.md`, which every role may read.

Run `clear/bin/clear status` at the start of a session. If a spec is current, start from its `requirements.md`
instead of re-reading the pages or the code.

## Zones

| Zone | Paths | Written by | Changed by |
|---|---|---|---|
| Source | `specs/*/requirements.md`, `specs/*/deltas/`, `units/*/contract/` | Drafter or a person | A delta that the spec owner approves |
| Evidence | `units/*/tests/audit/`, `specs/*/findings/` | Auditor only | The auditor, from the spec and contracts alone |
| Derived | `units/*/src/`, `units/*/tests/unit/`, `specs/*/design.md`, `specs/*/tasks.md`, and the user docs (`README.md`) | Builder or a person | Anything that passes the evidence |
| Process | `clear/`, `.githooks/`, `.github/`, `.gitignore`, `AGENTS.md`, `CLAUDE.md` | A person | The process owner, with a delta in `clear/deltas/` |
| Records | the `clear-records` branch | `clear/bin/clear report`, `approve` and `handcheck` only | Never rewritten |

The builder can read and run evidence, never edit it. A failing audit test means the code or the pages are wrong,
or the clause is: raise it, don't change the test.

## Layout

One folder per unit under `units/`. There is one unit, `site`:

```
units/site/
├── contract/site.md      what is published and how sync is called     <!-- clear-contract: site -->
├── src/
│   ├── sync.py           copies the pages in                          # clear-implements: site#<id>
│   └── public/           the published folder: the website's root
└── tests/audit/
    └── site/             evidence, auditor only                       # clear-clause: site#<id>
```

- `units/site/src/public/` holds content, not code. Only `sync.py` writes it, from the owner's working copies of
  the pages. Nobody edits a published page in place: change the working copy, then sync.
- Published pages carry no tags, because sync copies them as they are. The clauses they must meet are the spec's
  Requirements 1 to 3.

## Clauses

```
- [2.4] WHEN <trigger>, THE <Subject> SHALL <behaviour>.
  - Must not: <what must never happen>
  - Example: <concrete input> → <concrete result>
  - Decided: 2026-12-05. <why>
```

- IDs are written out and permanent once cited. Never renumber, reuse or insert; append the next free ID.
- A removed clause stays as a tombstone: `- [2.1] SUPERSEDED by 2.4 on <date> (delta <ticket>)`, `RETIRED`, or
  `MOVED to <spec>#<id>`.
- Tier 3 clauses should each have at least one Example.
- Cross-spec references carry the spec: `site#2.1`.
- Quote IDs in YAML: `"2.10"`.

## Deltas

Every change to clauses is a file `specs/<spec>/deltas/<ticket>-<kind>.md`, kind one of add, supersede, clarify,
retire, move. Ticket keys are `SITE-<n>` (no tracker). A bug fix is an Add whose regression test cites the new
clause and the violated one. A change with no delta (a refactor, or new page content that still meets the clauses)
must pass the existing evidence unchanged. A revert is a new delta. A delta whose change readers can see says
`visible: true`, and `README.md` changes with it (`clear/docs`).

Publishing new versions of the pages needs no delta while the clauses still hold: it is the same behaviour with
new content. A new page, a renamed page or a new kind of resource needs one.

## Tags

- Contract files carry `clear-contract: <spec>` near the top (in an HTML comment in Markdown).
- Implementation files (`.py`, `.sh`) list the clauses they implement near the top, **one clause per line**, in ID
  order: `# clear-implements: <spec>#<id>`.
- Each audit test is a `unittest` method with `# clear-clause: <spec>#<id>[, …]` on the line above it, and a
  docstring whose first line is its name, starting `<spec>#<id>:`.
- A test that needs something a runner may lack says so on the line after its clause tag:
  `# clear-needs: network`.

## Tests

- Evidence is Python `unittest`, standard library only. Results are PASS, FAIL, NOT RUN (a declared need the
  runner lacks, with the reason; blocks the release until it passes elsewhere or a named person checks it by hand)
  and BACKLOG (no evidence yet; Tier 3 only).
- A hand check belongs to one clause. It lapses when the clause's text changes, when a file tagged
  `clear-implements` with the clause changes, or when a file with no tag in the spec's units changes, the
  published pages among them. A change to another clause, or to the contract alone, leaves it standing (PROC-6).
- Every test has a time limit: `time_limit` (seconds) in the spec's front matter. A test past its limit is a FAIL.
- Property tests take their seed from `CLEAR_SEED` and print it on failure. A failure on a new seed is triaged by
  the auditor first: a wrong generator or oracle is fixed in the evidence, a code fault becomes a regression test
  with that seed.
- Tests never write inside the repository. Anything they create goes in a temporary folder they remove.

## Code

- Python 3.9 standard library and POSIX shell only. No third-party packages.
- No behaviour no clause asks for. Readable first; comments say why, briefly.

## Commits

- Commit only when the owner asks. Role settings belong to one checkout, never the shared config: with
  `extensions.worktreeConfig` on, run `git config --worktree core.hooksPath .githooks`,
  `git config --worktree clear.role <person|drafter|builder|auditor>`, `git config --worktree clear.tool …` and
  `git config --worktree clear.model …`. Never set `clear.*` or `core.hooksPath` without `--worktree`.
- One role per commit. `.githooks/prepare-commit-msg` writes the Role, Tool, Model and Session trailers from those
  settings; nobody types them. The builder never commits under `tests/audit/` or `findings/`.

## Checks

`clear/bin/clear check-pr` runs every check locally: ids, deltas, tags, roles, evidence, docs, hygiene, and
approvals (report-only for now). It also lists, as a report only, the process deltas in `clear/deltas/` that the
process owner hasn't signed. Run it before every merge. GitHub Actions also runs the evidence on every push
and pull request, and publishes the site only when it passes (`.github/workflows/site.yml`). Only reports written
by `clear/bin/clear report` to `clear-records` count, and only approvals written there by a person running
`clear/bin/clear approve`. An approval in a chat is not a gate.

## Auditing

The auditor works in a sandbox made by `clear/bin/clear worktree auditor site --export <dir>`: its role file,
`clear/environment.md`, the specs and deltas, the contract and the existing evidence, with stubs in place of the
pages and of `sync.py`. A coordinating agent copies the evidence back, runs it, and returns only the results. The
backward check is a fresh auditor session on a full, read-only copy.

## Publishing

1. Change the working copies of the pages (outside this repository).
2. Run `units/site/src/sync.py <folder holding the working copies>`.
3. Run `clear/bin/clear check-pr`. Fix the working copies, not the published ones, if the evidence fails.
4. Commit and push when the owner asks. The site is deployed from `units/site/src/public/` once the evidence
   passes, and only while the repository is public.
