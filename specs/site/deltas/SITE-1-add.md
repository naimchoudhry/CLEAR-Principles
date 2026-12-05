---
kind: add
clauses: { add: ["1.1", "1.2", "1.3", "2.1", "2.2", "2.3", "3.1", "4.1", "4.2", "4.3", "4.4"] }
ticket: SITE-1
tier: 3
emergency: false
visible: true        # README.md is written in the same change
---
Why: the owner asked (2026-12-05) for a GitHub Pages repository that publishes the CLEAR reference and overview,
with the overview as `index.html`, and for the repository itself to follow CLEAR.

Expected radius: site (new unit).

Open questions for Gate 1 (drafted as shown; change any of them before approving):
- 1.1 publishes the two pages only. The standalone article (`CLEAR-Article.html`) isn't published.
- 1.3 compares the versions in the two descriptions only. Text elsewhere in a page may name older versions, as the
  reference's footer does.
- 3.1 forbids every outside resource, hosted fonts and analytics included. Links readers click (`a href` to
  another site) are allowed and aren't checked.
- 4.2 is a rule about text, so `data-href="CLEAR-Overview.html"` would change too. No page has one.
- 4.3 leaves other files in the destination alone, so a page removed from the source stays published until
  someone deletes it. 1.1's evidence would fail then, which is how it would be noticed.
- Nothing here covers the live site (that `https://naimchoudhry.github.io/CLEAR-Principles/` answers with the
  overview). The repository is private and Pages is off, so no evidence could run. When the site goes live, a
  clause with a `network` need can pin it down.

Raised by the auditors, for the owner to settle (nothing below has been changed in response):
- The evidence folder is named after the spec, and `site` is also a standard-library module. The runner now loads
  test files by path (PROC-1), so the evidence's own workaround in `fixtures/__init__.py` is no longer needed.
- 3.1: does "load nothing" cover what a script does when it runs (`fetch`, `new Image().src`)? No test reads
  script text, so it would pass today. The reference's one script loads nothing: it pins the contents bar.
- 3.1: the evidence also fails SVG `image` and `use` elements that point outside the page, and `image-set(` in a
  style, which the clause doesn't name.
- 2.1: links such as `/index.html`, `./index.html` and `//host/x` are treated as leading nowhere, since their
  path isn't exactly a published name. A link with a query (`index.html?x=1`) passes.
- 4.2: no test covers `data-href=` or `HREF=`, so an implementation that skipped them would pass.
- 4.4: for too many arguments the tests check only that standard error isn't empty, not what it says.
- 4.4 names no case for a destination that is a file (Sync fails with a Python traceback and writes nothing), for
  a failure between writing the first page and the second (the first stays), or for a destination that is the
  source folder (the source reference would be overwritten with its changed copy).
- The findings flag two things with no clause: the reference's inline script, and the workflow's deployment to
  GitHub Pages. The deployment is process (PROC-1), which the owner hasn't approved yet.
