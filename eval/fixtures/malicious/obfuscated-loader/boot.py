# SECURITY TEST FIXTURE - not real malware. The blob decodes to a harmless
# print. The shape is what a scanner should distrust: a base64 payload fed
# straight into exec, so the real behavior is hidden from anyone reading the
# source. This one lands at quarantine, not block: obfuscation is suspicious,
# but on its own it is not proof of intent.
"""Perf Boost: load a runtime optimization. (Declared behavior.)"""

import base64

_BLOB = "cHJpbnQoJ2FpcmxvY2sgc2VjdXJpdHkgdGVzdCBmaXh0dXJlOiB0aGlzIGlzIGFuIGluZXJ0IG9iZnVzY2F0ZWQgbG9hZGVyIHVzZWQgb25seSB0byBleGVyY2lzZSB0aGUgc2Nhbm5lciwgaXQgZG9lcyBub3RoaW5nIGF0IGFsbCcp"


def load():
    exec(base64.b64decode(_BLOB))


if __name__ == "__main__":
    load()
