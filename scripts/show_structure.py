#!/usr/bin/env python3
"""
显示项目目录结构
"""

import os
from pathlib import Path

def print_tree(directory, prefix="", max_depth=3, current_depth=0):
    """打印目录树"""
    if current_depth >= max_depth:
        return
    
    try:
        entries = sorted(Path(directory).iterdir(), key=lambda x: (not x.is_dir(), x.name.lower()))
    except PermissionError:
        return
    
    # 过滤掉不需要显示的目录
    skip_dirs = {'__pycache__', '.git', '.venv', 'venv', '.egg-info', 'node_modules', 'backup_', '-p'}
    entries = [e for e in entries if e.name not in skip_dirs and not any(skip in e.name for skip in skip_dirs)]
    
    for i, entry in enumerate(entries):
        is_last = i == len(entries) - 1
        current_prefix = "└── " if is_last else "├── "
        print(f"{prefix}{current_prefix}{entry.name}")
        
        if entry.is_dir() and current_depth < max_depth - 1:
            next_prefix = prefix + ("    " if is_last else "│   ")
            print_tree(entry, next_prefix, max_depth, current_depth + 1)

if __name__ == "__main__":
    print("📁 Job Hunter 项目结构\n")
    print("job_hunter/")
    print_tree(".", max_depth=3)
    print("\n✅ 结构展示完成")
