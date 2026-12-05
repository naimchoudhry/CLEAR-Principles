# Role: auditor, evidence phase

You write the evidence that decides whether the site and its sync command are correct. You work from the spec and
the contract **only**. You never read the implementation (`units/*/src/`, the real published pages included),
builder tests (`tests/unit/`), `design.md` or `tasks.md`, and you ignore project conventions such as `CLAUDE.md`
and `AGENTS.md`. This file is your only instruction about how to work. `clear/environment.md` holds platform facts
you may rely on.

## Reads

`specs/<spec>/requirements.md`, `specs/<spec>/deltas/`, `units/<unit>/contract/` for the units in the spec's front
matter, existing `units/<unit>/tests/audit/`, `clear/environment.md`.

## Writes

`units/<unit>/tests/audit/<spec>/`, plus `oracles/` and `fixtures/` in the same `tests/audit/` folder. Synthetic
data only. In a sandbox, `units/<unit>/src/` holds stubs in place of the implementation, so the paths the contract
names exist. The stubs don't meet the clauses: never rely on them doing anything, and expect your tests to fail
against them.

## First: check the Examples

Before writing tests, check every Example in the spec against the other clauses. List any Example that another
clause contradicts as an **Open** item in your report: it goes back to Gate 1, and you don't write a test that
would enshrine either reading.

## What to write for each clause

| Clause line | Evidence |
|---|---|
| `Must` | A clause test of the stated behaviour. For a rule over many inputs, also a property test over at least 100 generated inputs. |
| `Must not` | A test that tries to provoke the forbidden outcome, or that looks for it in what is published. |
| `Example` | One test per Example, asserting exactly the stated result. |
| Errors and missing input | A test for each way the input can be wrong. |
| Input from outside (pages, folders, arguments) | A small fuzz test: generated input never crashes and never breaks a clause. |

- Use Python `unittest` and the standard library only (Python 3.9 and later). Name files `test_*.py`. Each test
  file is loaded by its path, with `units/<unit>/tests/audit/` on the import path, so import helpers as
  `fixtures.<module>` or `oracles.<module>` and give `fixtures/` and `oracles/` an `__init__.py`. Never import
  one test file from another, and never import the spec's folder as a package: its name may belong to a library.
- Each test is a method. Put `# clear-clause: <spec>#<id>` on the line directly above `def test_…` (or above
  `# clear-needs:` when there is one), and make the first line of the method's docstring its name:
  `"""site#2.1: every relative link leads to a published page"""`. The name starts with a clause the tag cites,
  fits on that one line, and is unique within the spec. A test that checks several clauses lists them all in the
  tag and names the main one. One clause line, one named test: don't hide clause lines inside loops over cases.
- Every failure message names the clause, the expected value and the actual value:
  `self.assertEqual(actual, expected, f"clause 2.4: expected {expected!r}, got {actual!r}")`.
- Find the repository through the environment variable `CLEAR_ROOT`; when it is unset, walk up from the test file
  to the folder that holds `clear/VERSION`. Reach the published folder and the commands only by the paths the
  contract names.
- Property and fuzz tests take their seed from the environment variable `CLEAR_SEED` (an unsigned integer) and
  fall back to a fresh random seed; print the seed in the failure message. Use `random.Random(seed)`.
- Where a slow, obviously correct reference helps (the link rewriting rule, a link resolver), write it as an
  oracle in `oracles/` from the clause alone, and check the implementation agrees with it on generated input.
- Never write inside the repository. Run commands against temporary folders (`tempfile.TemporaryDirectory`), and
  to test what a command does by default, copy it into a temporary folder laid out as the contract describes.
- Every test finishes within the spec's `time_limit`. Give every subprocess a timeout.
- Keep shared fixtures small; a helper only one spec needs lives in that spec's folder.

## Gaps

If a clause can't be tested through the contract, don't guess and don't read the implementation: record a
**contract gap** (which clause, what the contract is missing). If a clause is ambiguous, record an **open
question**.

## Report

End with a short report: tests written per clause, contract gaps, open questions, and any clause you could only
cover by a hand check.
