# Environment facts

Facts about the platform and toolchain that every role needs, the auditor included. Facts only, never a reading
of a clause. A person changes this file through a process delta. Each fact says how it was established.

## Toolchain (2026-12-05)

- The owner's machine: macOS 27.0.1 (26A434) on Apple silicon, Python 3.9.6 at `/usr/bin/python3`, git 2.54.0.
  (`sw_vers`, `python3 --version`, `git --version`.)
- GitHub Actions runs the same evidence on `ubuntu-latest`, with a newer Python 3. Evidence and code must run on
  Python 3.9 and later, with the standard library only.
- Run the evidence with `clear/bin/clear evidence site`. It runs each unit's `tests/audit/` folder in its own
  process, with the repository root as the working directory. It loads every `test_*.py` under that folder by its
  path, under a neutral module name, and puts the folder on the import path, so helpers import as
  `fixtures.<module>` and `oracles.<module>`. A test file can't import another test file.
- A spec's evidence folder is never imported as a package. It can't be: the spec `site` shares its name with a
  standard-library module, and from Python 3.11 that module is built into the interpreter and found before any
  folder. (Seen in the first CI run, on 2026-12-05: every test "did not run" on `ubuntu-latest`, and all passed
  on Python 3.9.6.)
- The runner sets `CLEAR_ROOT` (the repository's root, an absolute path), `CLEAR_SEED` (an unsigned integer, new
  on each run) and `CLEAR_PROVIDES` (a comma-separated list of what the runner provides; empty or `network`).
- A test's name is the first line of its method's docstring. The runner reports each test by that name.

## Python (observed 2026-12-05 on Python 3.9.6)

- `html.parser.HTMLParser` reports tag and attribute names in lower case, and attribute values with character
  references decoded. `handle_startendtag` calls `handle_starttag` by default, so `<meta … />` is seen too.
- The parser gives the text inside `<script>` and `<style>` to `handle_data` unparsed, so markup-like text there
  is not reported as tags.
- `subprocess.run([...], capture_output=True)` returns `returncode`, `stdout` and `stderr` as bytes unless
  `text=True` is passed.
- `tempfile.TemporaryDirectory()` on macOS is under `/var/folders/…`, and `/var` is a symbolic link to
  `/private/var`. Compare paths only after choosing one form.

## GitHub Pages (from GitHub's documentation, 2026-12-05)

- A site deployed by GitHub Actions is served exactly as the uploaded folder: no Jekyll build runs, so no
  `.nojekyll` file is needed. A request for the site's root serves `index.html`.
- Paths on the published site are case-sensitive.
- On the owner's plan, Pages can't be turned on while the repository is private (seen on the repository's Pages
  settings page).
