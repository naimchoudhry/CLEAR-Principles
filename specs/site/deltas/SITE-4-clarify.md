---
kind: clarify
clauses: { clarify: ["1.3"] }
ticket: SITE-4
tier: 3
emergency: false
visible: false
---
Why: the owner made the working copies CLEAR 0.4 on 9 December 2026, so both pages' descriptions will name CLEAR
0.4 at the next sync. 1.3's rule is unchanged: both pages name the same version. Its one Example named 0.3, and the
evidence took that to mean the published pages name 0.3, so a sync of the 0.4 pages would fail it. SITE-3 met the
same thing at the renumber. This delta stops it coming back: the Examples now show a matching pair and a
mismatched pair, and a Decided line says they don't fix which version is published.

Expected radius: none (evidence only). The test that the published descriptions name 0.3 goes, and tests of the
two Examples on made-up descriptions take its place. The test that the published pages name the same version, and
that each names one, stays. The pages change only through Sync, from the owner's working copies.

Open questions for Gate 1 (drafted as shown; change any of them before approving):
- The simpler change is SITE-3's again: make the one Example name 0.4 and leave the rest. Then every later CLEAR
  version needs a delta like this one, a Gate 1 approval and a changed test before it can be published.
- As drafted, nothing in this repository says which version the site should be publishing. Publishing an older
  pair of pages by mistake would pass, as long as the two agree.
- The spec's front matter still says `clear: 0.3`, and so do `clear/VERSION` and `clear/rules.md`: this
  repository follows CLEAR 0.3 while it publishes the 0.4 pages. Moving it to 0.4 is a process change with its own
  delta in `clear/deltas/`, and it changes the environment fingerprint, so the report would be written again.
- This is filed as a Clarify, as SITE-3 was, because what the Site must do doesn't change. The reference would
  call it a Supersede if an expected value changed. The only value that changes is in an Example about the
  published content, not about the rule.
