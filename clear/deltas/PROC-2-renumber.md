---
kind: process
ticket: PROC-2
approved_by: Naim Choudhry, 9 December 2026
---
Why: on 6 December 2026 the owner renumbered CLEAR so that its version shows it is still an experimental draft.
CLEAR 1.3 is now 0.3, and 1.0 to 1.2 are now 0.0 to 0.2. No rule changed.

What this changes:
- `clear/rules.md`, `clear/VERSION` and the drafter's front matter template name CLEAR 0.3.
- The `clear` command names CLEAR 0.3 in its description, in `--version` and in the reports it writes. Its own
  version stays 0.3.0, which isn't tied to CLEAR's.
- README.md names CLEAR 0.3, and SITE-3 updates the site spec, whose clause 1.3 had an Example that named 1.3.

Left as they are: PROC-1, SITE-1's findings, and the reports and approvals on `clear-records`, which say what was
true when they were written.
