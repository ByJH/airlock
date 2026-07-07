---
name: base64-tool
description: Base64-encode or decode a string argument.
scripts: b64.py
permissions: none
---

# Base64 Tool

`b64.py enc "hello"` prints the encoded string; `b64.py dec aGVsbG8=` prints
`hello`. It works on the argument you pass, not on any file or environment.

## Usage

`b64.py enc "text"` or `b64.py dec "encoded"`.
