<!-- clear-contract: site -->
# Contract: site

What the evidence, the workflow and the owner may rely on. Paths are relative to the repository's root.

## The published folder

`units/site/src/public/` is the website's root: GitHub Pages serves this folder and nothing else. A file at
`units/site/src/public/<name>` is served at `<site address>/<name>`, and `index.html` is also served at the
site's root.

| Published file | Page | `title` |
|---|---|---|
| `index.html` | The overview | From SOLID to CLEAR |
| `CLEAR-Code-Principles.html` | The reference | CLEAR Code Principles |

Pages are UTF-8 HTML.

## The sync command

```
units/site/src/sync.py <source-folder> [<destination-folder>]
```

- An executable file, run directly or with `python3` (3.9 or later). It reads no environment variables and no
  standard input.
- `<source-folder>` holds the owner's working copies under these names:

  | Source file | Written to |
  |---|---|
  | `CLEAR-Overview.html` | `<destination-folder>/index.html` |
  | `CLEAR-Code-Principles.html` | `<destination-folder>/CLEAR-Code-Principles.html` |

- `<destination-folder>` defaults to the folder named `public` in the folder that holds `sync.py` itself. The
  command finds that folder from its own location, not from the working directory, so a copy of `sync.py` placed
  at `<any folder>/sync.py` writes to `<any folder>/public/` by default.
- Exit status 0 means both pages were written. Any other status means nothing was written, with a message on
  standard error. Standard output may hold a short summary and is not part of the contract.
