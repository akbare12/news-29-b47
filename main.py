#!/usr/bin/env python3
"""news-29 b47: stdlib-only entrypoint — copies entry.png to the output dir."""
import os
import shutil


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        raise SystemExit("entry.png missing — run draw.py first")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    print(dst, os.path.getsize(dst))


if __name__ == "__main__":
    main()
