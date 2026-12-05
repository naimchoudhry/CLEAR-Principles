# The spec's test folder is named `site`, which collides with the standard library's `site` module (already
# imported when Python starts). Discovery visits `fixtures` before `site`, so drop the stdlib module here and
# let the folder `site/` import as a package. Nothing in the tests needs the stdlib `site` afterwards.
import sys as _sys

_m = _sys.modules.get("site")
if _m is not None and not hasattr(_m, "__path__"):
    del _sys.modules["site"]
