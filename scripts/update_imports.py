#!/usr/bin/env python3
"""
更新导入语句 - 将旧导入转换为新导入
"""

import os
from pathlib import Path

# 导入替换规则
IMPORT_RULES = [
    # 爬虫导入
    ("from src.crawlers import SmartCrawler", "from src.crawlers import SmartCrawler"),
    ("from src.crawlers import PineconeJobCrawler", "from src.crawlers import PineconeJobCrawler"),
    ("from src.crawlers import PersistentCrawler", "from src.crawlers import PersistentCrawler"),
    ("from src.crawlers import RealCrawler", "from src.crawlers import RealCrawler"),
    ("from src.crawlers import MultiSiteCrawler", "from src.crawlers import MultiSiteCrawler"),
    
    # Agent导入
    ("from src.agents import JobHunterCrew", "from src.agents import JobHunterCrew"),
    ("from src.agents import ResumeAnalyzer", "from src.agents import ResumeAnalyzer"),
    
    # 工具导入
    ("from src.tools.env_detector import", "from src.tools.env_detector import"),
    ("from src.tools import HotJobsAnalyzer", "from src.tools import HotJobsAnalyzer"),
    ("from src.tools import JobSearchTool", "from src.tools import JobSearchTool"),
    ("from src.tools import JobSearchToolV2", "from src.tools import JobSearchToolV2"),
]

def update_file(file_path):
    """更新单个文件的导入语句"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # 应用所有替换规则
        for old_import, new_import in IMPORT_RULES:
            if old_import in content:
                content = content.replace(old_import, new_import)
        
        # 如果内容有变化，写入文件
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"错误: {file_path} - {e}")
        return False

def update_all_imports(root_dir="."):
    """更新所有Python文件的导入语句"""
    root_path = Path(root_dir)
    updated_files = []
    total_files = 0
    
    print("🔄 开始更新导入语句...")
    print("="*50)
    
    # 遍历所有Python文件
    for py_file in root_path.rglob("*.py"):
        # 跳过虚拟环境和缓存目录
        if any(skip in str(py_file) for skip in ["__pycache__", ".venv", "venv", ".egg-info"]):
            continue
        
        # 跳过根目录（暂时）
        if py_file.parent == root_path:
            continue
        
        total_files += 1
        if update_file(py_file):
            updated_files.append(py_file)
            print(f"✓ 已更新: {py_file.relative_to(root_path)}")
    
    print("="*50)
    print(f"📊 统计: 共 {total_files} 个文件，更新 {len(updated_files)} 个")
    print("✅ 导入语句更新完成！")
    
    return updated_files

if __name__ == "__main__":
    import sys
    root_dir = sys.argv[1] if len(sys.argv) > 1 else "."
    updated = update_all_imports(root_dir)
