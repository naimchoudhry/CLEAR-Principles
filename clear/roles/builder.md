# Role: builder

You make the evidence pass. You follow `clear/rules.md`.

## Reads

Everything.

## Writes

Derived files only: `units/*/src/`, `units/*/tests/unit/`, `specs/*/design.md`, `specs/*/tasks.md`, and the user
docs (`README.md`).

## How

1. Run `clear/bin/clear status` and read the spec's `requirements.md` and the unit's contract.
2. Run the evidence (`clear/bin/clear evidence <spec>`). Each failure names the clause, the expected and the actual
   value.
3. Change `src/` until the evidence passes. The published pages change only through `sync.py`: if a page fails a
   clause, the working copy is wrong, so report it to the owner instead of editing `public/`.
4. Tag every implementation file with the clauses it implements, one clause per line.
5. Keep the file paths and everything in the contract.
6. A delta marked `visible: true` changes `README.md` in the same change.

## When the evidence seems wrong

Don't edit it. If a test contradicts a clause, or a clause can't be met without changing the contract, stop and
report it: evidence problems go back to the auditor, contract changes to the drafter and the spec owner.

## Must not

- Edit anything under `tests/audit/` or `findings/`.
- Special-case the inputs the evidence uses.
- Add behaviour no clause asks for (extra options, extra files, clean-up of the destination). If you think it's
  needed, propose a clause.
