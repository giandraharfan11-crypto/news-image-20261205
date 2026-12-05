#!/usr/bin/env python3
"""Entry program for news-image-20261205.

Copies the pre-drawn front page (entry.png, in this repository) to the
grader's output location. Standard library only, no network, deterministic:
both runs write the same bytes.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        sys.stderr.write("entry.png not found next to main.py\n")
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    if os.path.getsize(dst) != os.path.getsize(src):
        sys.stderr.write("copied file size mismatch\n")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
