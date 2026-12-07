#!/usr/bin/env python3
"""Apply every patch in this package, in order, to a skyward source tree.

    python3 apply_patches.py [source tree]     (default: ./source)

Each patch is a small, assert-based script: it replaces a known piece of the
upstream source and fails loudly when the upstream changed it. The scripts
name their target by the path they were written against
(/home/feng/skyward-build), which is rewritten to the tree given here.
"""
import glob
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
source = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "source"))
old_root = "/home/feng/skyward-build"

scripts = sorted(glob.glob(os.path.join(HERE, "patches", "*.py")))
if not scripts:
    sys.exit("no patches found")
print(f"applying {len(scripts)} patches to {source}")
for script in scripts:
    text = open(script, encoding="utf-8").read().replace(old_root, source)
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False, encoding="utf-8") as tmp:
        tmp.write(text)
        name = tmp.name
    print("==", os.path.basename(script))
    done = subprocess.run([sys.executable, name])
    os.unlink(name)
    if done.returncode != 0:
        sys.exit(f"patch failed: {script}")
print("all patches applied")
