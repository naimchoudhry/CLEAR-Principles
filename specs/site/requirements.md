---
clear: 0.3
spec: site
tier: 3
owners:
  spec: "@naimchoudhry"
  product: "@naimchoudhry"
units: [site]
evidence: tests/audit/site/
run: "clear/bin/clear evidence site"
setup: none
time_limit: 30
---

# Site

What the CLEAR website publishes, and how the pages get into this repository. The site is two pages: the overview,
"From SOLID to CLEAR", which is the site's front page, and the reference, "CLEAR Code Principles". The owner
writes both outside this repository, where the overview is a file named `CLEAR-Overview.html`. Sync copies them
into the published folder, which GitHub Pages serves as the site's root.

The contract (`units/site/contract/site.md`) names the published folder and says how Sync is called. In Examples,
`S` is a source folder and `D` a destination folder, both temporary, and "relative link" means the `href` of an
`a` element that doesn't start with a scheme such as `https:` or `mailto:`.

Subjects: THE Site (the files in the published folder), THE Sync (the sync command).

### Requirement 1: What is published

- [1.1] THE Site SHALL hold exactly two files, at the top of the published folder: the overview as `index.html`
  and the reference as `CLEAR-Code-Principles.html`.
  - Must not: hold any other file or any folder, such as a spec, a test, a script, a hidden file or a page named
    `CLEAR-Overview.html`.
  - Example: listing the published folder → `CLEAR-Code-Principles.html`, `index.html`.
  - Example: the `title` of `index.html` is "From SOLID to CLEAR", and the `title` of
    `CLEAR-Code-Principles.html` is "CLEAR Code Principles".

- [1.2] THE Site's pages SHALL each be a complete HTML document: it starts with `<!doctype html>` in any letter
  case, its `html` element has a `lang`, and its head has a `meta` with `charset` "utf-8" in any letter case, a
  `meta` named `viewport`, and a `title` that isn't empty.
  - Example: `index.html` starts with `<!doctype html>` and has `<html lang="en-GB">`.

- [1.3] THE Site's pages SHALL name the same CLEAR version: the first `CLEAR <major>.<minor>` in each page's
  `meta` named `description` is the same.
  - Must not: publish a page whose description names no CLEAR version.
  - Example: descriptions "A short overview of CLEAR 0.4, the agent-era successor…" and "CLEAR 0.4: experimental
    code principles…" → both name 0.4, so the pages agree.
  - Example: one description names CLEAR 0.4 and the other CLEAR 0.3 → a failure, whichever page names which.
  - Decided: 2026-12-09 (SITE-4). The Examples show the rule. They don't say which version is published, so a
    new CLEAR version needs no delta.

### Requirement 2: Links

- [2.1] THE Site's pages SHALL have no relative link that leads nowhere: the path of each relative link names a
  published page, or is empty for a link within the same page, and a link with a fragment leads to an element
  with that `id` in the page it names.
  - Must not: link to a file that isn't published, or to `CLEAR-Overview.html`.
  - Example: `href="CLEAR-Code-Principles.html#adopt-h"` in `index.html` → `CLEAR-Code-Principles.html` has an
    element whose `id` is `adopt-h`.
  - Example: `href="#zones-h"` in `CLEAR-Code-Principles.html` → that page has an element whose `id` is
    `zones-h`.

- [2.2] THE Site's pages SHALL link to each other: `index.html` has a link to `CLEAR-Code-Principles.html`, and
  `CLEAR-Code-Principles.html` has a link to `index.html`.
  - Example: `CLEAR-Code-Principles.html` holds a link whose `href` is `index.html`.

- [2.3] THE Site's pages SHALL give each `id` to one element only.
  - Example: no `id` value appears twice in `CLEAR-Code-Principles.html`.

### Requirement 3: Self-contained pages

- [3.1] THE Site's pages SHALL load nothing but themselves: no script, style sheet, image, font, frame or media
  from a file or from another address. Scripts and styles are written in the page, and drawings are inline SVG.
  - Must not: have an element with a `src`, `srcset`, `poster` or `data` attribute; a `link` element; a `base`,
    `iframe`, `object` or `embed` element; `@import` in a style; or `url(…)` in a style or attribute with
    anything but a fragment of the same page.
  - Must not: have a script that asks the network for anything when it runs: a request, a connection, a beacon, an
    imported module or an image it creates. In a script's text that means none of `fetch(`, `XMLHttpRequest`,
    `WebSocket`, `EventSource`, `sendBeacon`, `import(`, `importScripts`, `new Image` and `.src =`, and no
    `import` statement.
  - Example: a script holding `fetch("https://example.com/x")` or `new Image().src = "a.png"` is a failure. A
    script that only reads and changes the page it is in, as the reference's does to pin its contents bar, is not.
  - Decided: 2026-12-05 (SITE-2). The rule is about what a script does; the list is how the evidence checks it
    without a browser. The list is checked as text, so a mention in a comment fails too, which keeps the check
    simple.
  - Example: `fill="url(#dg-h)"` in an inline SVG is allowed, since it names an element of the same page.
  - Example: `<script src="app.js"></script>`, `<img src="a.png">`, `<link rel="stylesheet" href="s.css">` and
    `background: url(https://example.com/a.png)` are each a failure.
  - Decided: 2026-12-05. A page that needs no other file can be saved, mailed or opened from disk and still work,
    and it tells no other site that someone is reading it.

### Requirement 4: Sync

- [4.1] WHEN Sync is run with a source folder that holds `CLEAR-Overview.html` and `CLEAR-Code-Principles.html`,
  THE Sync SHALL write the overview to `index.html` and the reference to `CLEAR-Code-Principles.html` in the
  destination folder, each byte for byte as in the source except for the change in 4.2, and SHALL exit with
  status 0.
  - Must not: change, add or remove any other byte, such as a line ending or a final newline; or change either
    source file.
  - Example: `S/CLEAR-Overview.html` holds `<p>Hello</p>` with no final newline → `D/index.html` holds exactly
    those 12 bytes.
  - Example: a source folder whose path has spaces, such as `/tmp/x/From SOLID to CLEAR`, works the same.

- [4.2] WHEN Sync writes a page, THE Sync SHALL change each link to the overview's source name so that it leads to
  `index.html`: every `href="CLEAR-Overview.html"` becomes `href="index.html"`, every
  `href="CLEAR-Overview.html#` becomes `href="index.html#`, and the same with single quotes in place of double
  quotes.
  - Must not: change the name anywhere else, such as in text, in another attribute's value, or inside a longer
    file name or path.
  - Example: `<a href="CLEAR-Overview.html">Start</a>` → `<a href="index.html">Start</a>`.
  - Example: `<a href='CLEAR-Overview.html#why'>` → `<a href='index.html#why'>`.
  - Example: `See CLEAR-Overview.html`, `href="CLEAR-Overview.html.bak"`, `href="docs/CLEAR-Overview.html"`,
    `href="clear-overview.html"` and `href="CLEAR-Overview.html?x=1"` stay as they are.
  - Decided: 2026-12-05. The rule is a rule about text, not about parsed HTML, so it can be checked byte for byte.
    Both pages get the same change, so a link from the overview to itself still works once it is `index.html`.

- [4.3] WHEN Sync is run without a destination folder, THE Sync SHALL write to the folder named `public` beside
  the sync command; WHEN the destination folder doesn't exist, THE Sync SHALL create it.
  - Must not: remove or change any other file in the destination folder.
  - Example: `D` holds `notes.txt` before Sync runs → `notes.txt` is unchanged afterwards.
  - Example: destination `D/new/site`, which doesn't exist → Sync creates it and writes both pages there.

- [4.4] WHEN the source folder is missing, isn't a folder, or lacks either page, or Sync is given no arguments or
  more than two, THE Sync SHALL write nothing, SHALL print a message on standard error that names what is wrong,
  and SHALL exit with a status other than 0.
  - Must not: write one page when the other is missing, or create the destination folder.
  - Example: `S` holds only `CLEAR-Overview.html` → status isn't 0, standard error names
    `CLEAR-Code-Principles.html`, and `D` is as it was.
  - Example: Sync with no arguments → status isn't 0, and standard error isn't empty.
