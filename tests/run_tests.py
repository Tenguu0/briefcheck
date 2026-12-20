#!/usr/bin/env python3
"""Runner offline tanpa pytest: python3 tests/run_tests.py"""
import os, sys, traceback
sys.path.insert(0, os.path.dirname(__file__))
import test_briefcheck as t
names = [n for n in dir(t) if n.startswith("test_")]
failed = 0
for n in names:
    try:
        getattr(t, n)(); print(f"PASS {n}")
    except Exception:
        failed += 1; print(f"FAIL {n}"); traceback.print_exc()
print(f"{len(names)-failed}/{len(names)} passed")
sys.exit(1 if failed else 0)
