---
kind: clarify
clauses: { clarify: ["3.1"] }
ticket: SITE-2
tier: 3
emergency: false
visible: false
---
Why: both auditors asked whether 3.1's "load nothing" covers what an inline script does when it runs. The Must
nots named elements and attributes only, so a script that fetched from another address would have passed. This
adds a Must not line for scripts. No behaviour changes: the reference's one script only pins the contents bar.

Expected radius: none (evidence only).

Open questions for Gate 1 (drafted as shown; change any of them before approving):
- The list is the drafter's choice of the common ways a script reaches the network. It can miss a new API, and it
  fails a script that merely mentions one of the names.
- 4.4's wording (what an error message must say, a destination that is a file, a failure between the two writes)
  and 4.2's upper-case `HREF=` and unquoted `href=` are still open. They aren't part of this delta.
