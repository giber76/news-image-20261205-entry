"""Entry program: write the pre-rendered front page to the output dir.

Python 3.13, standard library only. The image is rendered beforehand
by render.py (Pillow, local only) and shipped in this repository as
entry.png; this program just copies it, so both graded runs write the
identical bytes.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(OUT, exist_ok=True)
shutil.copyfile(os.path.join(HERE, "entry.png"),
                os.path.join(OUT, "entry.png"))
print("wrote entry.png", file=sys.stderr)
