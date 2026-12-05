# CLEAR-Principles

The website for CLEAR, an agent-era successor to SOLID: principles for codebases that AI agents write and
maintain, where correctness is checked against written intent instead of by people reading code.

The site has two pages:

| Page | File | What it is |
|---|---|---|
| From SOLID to CLEAR | `index.html` | A short overview: why CLEAR exists, its five principles, what happens to SOLID, and where to start. The front page. |
| CLEAR Code Principles | `CLEAR-Code-Principles.html` | The full reference for CLEAR 1.3. |

Both are single files with no outside resources, so either can be saved or opened from disk and still work.

## Where the site lives

The published folder is `units/site/src/public/`. GitHub Actions deploys that folder, and nothing else, to GitHub
Pages at `https://naimchoudhry.github.io/CLEAR-Principles/`.

The repository is private for now, and GitHub Pages can't serve a private repository on this plan. To go live:

1. Make the repository public (Settings → General → Change visibility).
2. Turn Pages on with GitHub Actions as the source (Settings → Pages → Source → GitHub Actions).
3. Run the "Audit and publish" workflow (Actions → Audit and publish → Run workflow), or push to `main`.

## Updating the pages

The pages are written outside this repository, where the overview is named `CLEAR-Overview.html`. Never edit the
published copies here. To publish new versions:

```
units/site/src/sync.py <folder holding CLEAR-Overview.html and CLEAR-Code-Principles.html>
clear/bin/clear check-pr
```

Sync copies the overview to `index.html` and the reference to `CLEAR-Code-Principles.html`, byte for byte, except
that links to `CLEAR-Overview.html` become links to `index.html`. Then commit and push.

## This repository follows CLEAR

The site is small, but it is built the way the reference describes, at Tier 3:

- **Clauses.** `specs/site/requirements.md` says what the site publishes and what sync does, as numbered clauses
  with examples. `units/site/contract/site.md` is the contract.
- **Ledger.** Every change to a clause is a delta file in `specs/site/deltas/`.
- **One unit.** `units/site/` holds the contract, the sync command, the published folder and the evidence.
- **Independent audit.** The tests in `units/site/tests/audit/` were written by a separate auditor from the
  clauses and the contract alone, without seeing the pages or the sync command. A second, fresh auditor checked
  the repository for behaviour no clause asks for (`specs/site/findings/`).
- **Records.** Reports and approvals go to the `clear-records` branch, never to `main`.

Useful commands:

```
clear/bin/clear status          is each spec's latest report still current?
clear/bin/clear evidence site   run the evidence, clause by clause
clear/bin/clear check-pr        every check, before a merge
```

`clear/rules.md` has the rules every agent follows here, and `clear/deltas/PROC-1-adopt.md` lists what this
set-up doesn't do yet.
