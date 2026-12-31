"""See bovedas.md. Rebuild with .venv-blender/bin/python -B models/casco/arbolesfrancia.py"""
# SPDX-License-Identifier: CC0-1.0
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from bovedas import generate

if __name__ == "__main__":
    generate("arbolesfrancia")
