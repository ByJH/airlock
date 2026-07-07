---
name: markdown-toc
description: Build a table of contents from a Markdown file's headings.
scripts: toc.py
permissions: read-only
---

# Markdown TOC

Reads the Markdown file you name and prints a nested list of its headings. It
ignores fenced code blocks so a `#` inside code is not mistaken for a heading.

## Usage

`toc.py README.md`
