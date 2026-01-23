#!/usr/bin/env python3
"""
Launcher to ensure the local `job_hunter` package root is on sys.path
and then import the crawler module so `src` package can be resolved.
"""
import os
import sys

# Ensure this repo's job_hunter folder is on sys.path
here = os.path.dirname(os.path.abspath(__file__))
if here not in sys.path:
    sys.path.insert(0, here)

print("sys.path[0] set to:", sys.path[0])

try:
    from src.crawlers.multi_site_crawler import multi_site_crawler
    print("IMPORT_OK: src.crawlers.multi_site_crawler loaded")
except Exception as e:
    print("IMPORT_FAIL:", e)
    raise
