---
kind: process
ticket: PROC-3
approved_by: Naim Choudhry, 9 December 2026
---
Why: on 7 December 2026 the CLEAR reference, which this repository publishes, gained a rule from Markdown Studio's
PROC-5 and PROC-7: evidence that several specs share runs once, and `clear report` takes any number of specs
(`clear report [spec…]`). This repository's `clear` command (0.3.0) is behind that in one place, and this delta
records the gap. It changes no file but itself.

The gap:
- `clear report` takes one spec, or none for every spec. It can't be given several.

What already matches the reference:
- `clear check-pr` and `clear report` collect the audit modules of the specs they cover and run them once, with one
  seed.

Accepted for now:
- The repository has one spec, `site`, so there is nothing to name a second time and nothing runs twice. Close the
  gap before a second spec is added, by taking Markdown Studio's PROC-7 change to `cmd_report`.

Also seen, and left as it is:
- A report is filed under its five fingerprints alone. A second run on the same fingerprints writes over the first
  one's file, and only the history of `clear-records` keeps the earlier report. The reference files a report under
  its fingerprints and its run, so each run keeps its own.
