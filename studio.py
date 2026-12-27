#!/usr/bin/env python3
"""Shortcut. The real script: skills/vlow-studio/scripts/studio.py"""
import runpy
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent / "skills/vlow-studio/scripts"
sys.path.insert(0, str(SCRIPTS))
runpy.run_path(str(SCRIPTS / "studio.py"), run_name="__main__")
