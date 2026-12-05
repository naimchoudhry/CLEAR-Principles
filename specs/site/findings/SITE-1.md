# Findings: SITE-1 · 2026-12-05
Auditor: claude-sonnet-5-5 in Claude Code (desktop app), separate sub-agent session, fresh session

Scope read: `CHANGE.diff`, `specs/site/requirements.md`, `specs/site/deltas/SITE-1-add.md`, `units/site/contract/site.md`,
`units/site/src/sync.py`, both pages in `units/site/src/public/` (searched for tags, attributes, `url(`, scripts, links),
and everything under `units/site/tests/audit/`. I ran only read-only commands: a read-only Python check of the two
published pages with the evidence's own checker (all of 1.2, 1.3, 2.1, 2.3 and 3.1 come out clean on the real pages), and
searches. I did not run Sync or the evidence.

## Behaviour map
| File | Behaviour | Clause |
|---|---|---|
| `units/site/src/sync.py:32-33` | Refuses (message on stderr, exit 1) when given no arguments or more than two. | site#4.4 |
| `units/site/src/sync.py:35` | Destination is the second argument, or `public` beside the real location of `sync.py` (symlinks followed, working directory ignored). | site#4.3 |
| `units/site/src/sync.py:36-37` | Refuses when the source is missing or isn't a folder, naming it. | site#4.4 |
| `units/site/src/sync.py:38-40` | Refuses when either source page is missing, naming the missing page(s). | site#4.4 |
| `units/site/src/sync.py:41-42` | Reads and rewrites both pages before creating or writing anything, so a refusal leaves the destination as it was. | site#4.4 |
| `units/site/src/sync.py:20-28` | Replaces `href="CLEAR-Overview.html"` and `href="CLEAR-Overview.html#` (and the single-quote forms) with `index.html`, on bytes, in both pages, and nothing else. | site#4.2 |
| `units/site/src/sync.py:42,45` | Reads and writes bytes with no decoding, so line endings, final newline and every other byte survive. | site#4.1 |
| `units/site/src/sync.py:16,44-45` | Writes the overview to `index.html` and the reference to `CLEAR-Code-Principles.html`, replacing existing copies and touching no other file. | site#4.1, site#4.3 |
| `units/site/src/sync.py:43` | Creates the destination folder and any missing parents. | site#4.3 |
| `units/site/src/sync.py:46` | Prints a one-line summary on standard output. | none needed: the contract says standard output "is not part of the contract" |
| `units/site/src/sync.py:46-50` | Exits 0 only after both pages are written. | site#4.1 |
| `units/site/src/public/` (folder) | Holds `index.html` and `CLEAR-Code-Principles.html` only: no other file, folder or hidden file. | site#1.1 |
| `units/site/src/public/index.html:7` | Title "From SOLID to CLEAR". | site#1.1 |
| `units/site/src/public/CLEAR-Code-Principles.html` (head) | Title "CLEAR Code Principles". | site#1.1 |
| both pages, lines 1-7 | `<!doctype html>`, `<html lang="en-GB">`, charset utf-8, viewport, non-empty title. | site#1.2 |
| both pages, `meta description` (line 6) | Both name CLEAR 1.3 first. | site#1.3 |
| `index.html` (26 `href` values) | Links to the reference, 24 of them with a fragment; every fragment is an id in the reference. No link to `CLEAR-Overview.html`. | site#2.1, site#2.2 |
| `CLEAR-Code-Principles.html:223,854` | Links back to `index.html`; the other 100 links are same-page fragments that resolve. | site#2.1, site#2.2 |
| both pages | No repeated `id`. | site#2.3 |
| both pages | No `src`, `srcset`, `poster`, `data`, `link`, `base`, `iframe`, `object`, `embed`, `@import`; every `url(...)` is a `#fragment` of the same page; all drawings are inline SVG. | site#3.1 |
| both pages | No link to another site at all: no `http`, `https` or `mailto` anywhere. | allowed by site#3.1 (not checked) |
| `CLEAR-Code-Principles.html:2237-2278` | Inline script: after the contents pills scroll out of view, builds a second, fixed copy of them at the top of the page (`.pinbar`), marks the pill of the section being read with `aria-current`, and scrolls that pill into view. | none (see Flags) |
| `CLEAR-Code-Principles.html:181-187`, `index.html:30,65,96,159-171` | Styling: dark mode, responsive breakpoints, hover states, smooth scrolling, reduced-motion handling. | none; presentation of the pages' own content (see Open) |
| `.github/workflows/site.yml:31-48` | A `publish` job uploads `units/site/src/public` and deploys it to GitHub Pages when `main` passes and the repository is public. | none (see Flags) |
| `.github/workflows/site.yml:18-29` | Runs the evidence and `clear check-pr` on push and pull request. | process, PROC-1 (see Flags: outside radius) |
| `clear/**`, `.githooks/prepare-commit-msg`, `.github/CODEOWNERS`, `.gitignore`, `AGENTS.md`, `CLAUDE.md`, `README.md` | Process set-up, agent instructions, commit trailers, ignore rules, owners, documentation. | PROC-1 and the SITE-1 `visible: true` line; no site clause |

## Flags
- FLAG (no clause) `units/site/src/public/CLEAR-Code-Principles.html:2237-2278`: the reference carries a script that pins a copy of the contents pills to the top, highlights the current section and scrolls the pills. It loads nothing, so 3.1 allows it, but no clause asks for it, and the overview has no script. Suggest: add a clause for the pinned contents bar (or say that page behaviour is the owner's and not specified), or remove the script.
- FLAG (no clause) `.github/workflows/site.yml:31-48`: the workflow deploys the published folder to GitHub Pages. The SITE-1 delta says nothing covers the live site, and PROC-1 mentions the deployment only as process. Suggest: add a clause (or a process clause) saying what is deployed and when, or leave it out until the site goes live.
- FLAG (outside radius): SITE-1 lists the unit `site` only ("Expected radius: site (new unit)"). The change also adds `clear/` (rules, roles, environment, tiers, models, dependencies, `clear/bin/clear`, sandbox stubs, `clear/deltas/PROC-1-adopt.md`), `.github/workflows/site.yml`, `.github/CODEOWNERS`, `.githooks/prepare-commit-msg`, `.gitignore`, `AGENTS.md` and `CLAUDE.md`. `README.md` is allowed by the delta's `visible: true`. PROC-1 covers the rest but its approval reads "process owner (pending)" (`clear/deltas/PROC-1-adopt.md:4`). Suggest: approve PROC-1 before merging, or split these files into their own change.
- FLAG (evidence weaker than clause), site#3.1: the checks read markup only, never a script's text. `fixtures/pagecheck.py:56` collects `script_texts` but nothing reads them, and `external_problems` (`fixtures/pagecheck.py:192-213`) tests only elements, attributes and CSS. The clause says the pages "load nothing but themselves" and its Decided line says a page "tells no other site that someone is reading it". Break that still passes: add `<script>new Image().src = "https://example.com/p.gif?" + location.href</script>` (or `fetch("https://example.com/")`) to either page, or `<body background="a.png">`. No element, attribute or `url(` is flagged, so `test_self_contained.py:16-19` (`test_pages_load_nothing_but_themselves`) and the property test at `test_self_contained.py:99-117` stay green. (The Must-not list is syntactic, so this may be a gap in the clause rather than in the test; see Open.)
- FLAG (evidence weaker than clause), site#4.2: every candidate in the evidence has `href=` at the start of a token or after a space (`fixtures/gen.py:6-9`, `test_sync_rewrite.py:10-20`), and none has `data-href=`, `xhref=` or `HREF=`. The clause says every `href="CLEAR-Overview.html"` changes, and the delta's Open list says `data-href="CLEAR-Overview.html"` would change too. Break that still passes: a Sync that skips `href=` when the character before it is `-` or a letter (`(?<![-\w])href=`) leaves `data-href="CLEAR-Overview.html"` unchanged, and `test_sync_rewrite.py:105-118` (`test_property_generated_pages_are_rewritten_as_the_rule_says`) and `test_sync_rewrite.py:80-85` still pass. The same holds for a Sync that matches `HREF=` as well (the clause is lower-case).
- FLAG (evidence weaker than clause), site#4.4: the clause says the message "names what is wrong", but for a wrong number of arguments the tests ask only for a non-empty message. Break that still passes: a Sync that prints `error` and exits 1 for three or four arguments, and for none. `test_sync_errors.py:70-75` (`test_more_than_two_arguments`) calls `_refused_and_untouched` with no names, and `test_sync_errors.py:32-36` and the fuzz at `test_sync_errors.py:147-149` check `res.err.strip()` and the absence of "Traceback" only. (For no arguments the clause's Example asks only for a non-empty message, so only the too-many case is weaker than the clause.)

No FLAG (untagged): `sync.py` has four `clear-implements:` lines (`units/site/src/sync.py:8-11`), one clause each, and 4.1 to 4.4 are all implemented in it. The published pages carry no tags, as the rules say. No FLAG (tombstone): the delta only adds clauses, and no test or tag cites a retired or superseded one.

## Open
- site#3.1: does "load nothing but themselves" cover what a script does at run time (beacons, `fetch`, `new Image`), or only the listed elements and attributes? Gate 1 should say which; if the first, the evidence needs a check on script text (and probably `meta http-equiv="refresh"`, `body background` and `a ping`).
- site#4.4 and the contract: a destination that exists as a file, or whose parent is a file, is not one of the conditions the clause lists. The contract says any non-zero status means nothing was written, and `test_sync_errors.py:117-122` cites 4.4 for it. Today `sync.py:43` raises an uncaught `FileExistsError`: status 1, nothing written, but a Python traceback on standard error rather than a message. Should the clause name this case, and should it forbid a traceback (the fuzz test at `test_sync_errors.py:149` does for the cases it generates)?
- site#4.4 and the contract ("Exit status 0 means both pages were written. Any other status means nothing was written"): the two pages are written one after the other (`sync.py:44-45`). If the second write fails (disk full, permissions), the first stays in place and the status is non-zero. No clause or test covers this.
- site#4.1 ("must not change either source file"): when the destination is the source folder, Sync overwrites the source's `CLEAR-Code-Principles.html` with its rewritten copy. Nothing refuses this and no test tries it.
- site#4.3 and the contract ("the folder that holds `sync.py` itself"): `sync.py:35` uses `Path(__file__).resolve()`, so a symlink to `sync.py` writes beside the real file, not beside the link. The tests copy the file, so they don't show which is meant.
- No clause fixes the content or look of the pages (headings, text, styling, the script above); clauses 1 to 3 pin only structure, links and self-containment. Is that intended, with the owner's working copies as the only source of content? It means a page can change completely and pass.
- `test_sync_copy.py:32` tags a test `site#4.1, site#1.1`. The rules allow several clauses on a test tag, but the test checks 4.1's byte copy and the destination's listing, which is only loosely 1.1 (1.1 is about the published folder, not a sync destination).
