"""Entrypoint: copy the pre-rendered entry.png into MAKEFUN_OUTPUT_DIR.

No image work happens here — the picture is already in this repo next to
this file. The copy goes through a temp file plus an atomic rename so a
reader never sees a half-written output.
"""

import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "entry.png")

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)

target = os.path.join(out_dir, "entry.png")
staging = target + ".tmp"
shutil.copyfile(SOURCE, staging)
os.replace(staging, target)
