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
