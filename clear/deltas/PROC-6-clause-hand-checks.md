---
kind: process
ticket: PROC-6
approved_by: Naim Choudhry, 9 December 2026
---
Why: a hand check here was keyed to the whole spec, its contract and its unit, so any change to any of the three
lapsed every hand check the spec had. CLEAR 0.4 keys a hand check to its clause ("Checks signed by hand"), and the
owner asked on 9 December 2026 for this repository to do the same, as CLEARView's PROC-10 and Markdown Studio's
PROC-9 do.

What this changes:
- `clear/bin/clear`: `handcheck` records a check under its clause's key, and `status`, `evidence` and `report` count
  a check only while that key is unchanged. The key covers the clause's text, the files tagged `clear-implements`
  with the clause, and the files with no tag in the spec's units. Each record also lists the tagged files.
- `clear/rules.md`: one line in Tests says when a hand check lapses.

What that means here, with one unit:
- `sync.py` is tagged with site#4.1 to 4.4. A change to it lapses the hand checks of those four clauses only.
- The two published pages carry no tag, as they are content. Publishing a new copy of either lapses every hand
  check of the spec. That is CLEAR 0.4's rule for untagged files, and here it is the right answer for the clauses
  about the pages.
- A change to another clause's text, or to the contract alone, lapses nothing.

Where this departs from CLEAR 0.4:
- The contract is left out of the key, as in the reference's own rule: a contract change counts through the tagged
  source that changes with it.
- No limit of five releases. This repository tags no releases, as a push to `main` is the release, so there is
  nothing to count. To add one, write a new delta that says what a release is here.
- `.github/workflows/site.yml` is in no key, as it was in none before.
- The repository still follows CLEAR 0.3. This takes one rule from 0.4 and no other.

Left as they are:
- `clear/VERSION` and the command's version, 0.3.0. No verdict changes, so no report goes stale.
- Records. There are no hand checks on `clear-records` and no test declares a need, so nothing lapses and no
  baseline of old keys is kept.
- Clauses, contracts, evidence and the other checks.

Tested on 9 December 2026, in a scratch clone with a copy of the records, so that no real record was written:
- Hand checks of site#1.1 and site#4.1 recorded there. Both stood.
- A line added to the contract: both stood. Clause 1.2's text changed: both stood. Clause 1.1's text changed: 1.1
  lapsed and 4.1 stood.
- A line added to `sync.py`: 4.1 lapsed and 1.1 stood. A line added to a published page: both lapsed.
- Each change undone: both stood again. `status` said CURRENT and `tags` passed.
