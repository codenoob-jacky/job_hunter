#!/usr/bin/env python3
"""
Job Hunter 文件整合脚本
自动复制和更新导入语句
"""

import os
import shutil
from pathlib import Path

# 定义文件映射关系
FILE_MAPPINGS = {
    # 爬虫文件
    "crawlers": [
        ("smart_crawler.py", "src/crawlers/smart_crawler.py"),
        ("pinecone_crawler.py", "src/crawlers/pinecone_crawler.py"),
        ("persistent_crawler.py", "src/crawlers/persistent_crawler.py"),
        ("real_crawler.py", "src/crawlers/real_crawler.py"),
        ("multi_site_crawler.py", "src/crawlers/multi_site_crawler.py"),
    ],
    # Agent文件
    "agents": [
        ("job_hunter_crew.py", "src/agents/job_hunter_crew.py"),
        ("resume_analyzer.py", "src/agents/resume_analyzer.py"),
    ],
    # 工具文件
    "tools": [
        ("env_detector.py", "src/tools/env_detector.py"),  # 已创建
        ("hot_jobs_analyzer.py", "src/tools/hot_jobs_analyzer.py"),
        ("job_search_tool.py", "src/tools/job_search_tool.py"),
        ("job_search_tool_v2.py", "src/tools/job_search_tool_v2.py"),
    ],
    # 测试文件
    "tests": [
        ("test_crawler.py", "tests/test_crawler.py"),
        ("test_pinecone.py", "tests/test_pinecone.py"),
        ("test_pinecone_simple.py", "tests/test_pinecone_simple.py"),
        ("test_job_details.py", "tests/test_job_details.py"),
        ("test_multi_crawler.py", "tests/test_multi_crawler.py"),
        ("test_simple_details.py", "tests/test_simple_details.py"),
    ],
    # 数据处理脚本
    "data": [
        ("url_dedup.py", "data/url_dedup.py"),
        ("pinecone_dedup.py", "data/pinecone_dedup.py"),
        ("data_validator.py", "data/data_validator.py"),
    ],
    # 辅助脚本
    "scripts": [
        ("debug_crawler.py", "scripts/debug_crawler.py"),
        ("delete_example_data.py", "scripts/delete_example_data.py"),
        ("fix_data_loss.py", "scripts/fix_data_loss.py"),
        ("hybrid_job_source.py", "scripts/hybrid_job_source.py"),
        ("hybrid_simple.py", "scripts/hybrid_simple.py"),
        ("analyze_structure.py", "scripts/analyze_structure.py"),
        ("check_pinecone_urls.py", "scripts/check_pinecone_urls.py"),
    ],
    # 文档
    "docs": [
        ("README.md", "docs/README.md"),
        ("CRAWLER_GUIDE.md", "docs/CRAWLER_GUIDE.md"),
        ("CRAWLER_QUICKSTART.md", "docs/CRAWLER_QUICKSTART.md"),
        ("PINECONE_GUIDE.md", "docs/PINECONE_GUIDE.md"),
        ("INSTALL.md", "docs/INSTALL.md"),
        ("RENDER_DEPLOY.md", "docs/RENDER_DEPLOY.md"),
    ],
    # 服务文件
    "services": [
        ("app.py", "src/services/app.py"),
        ("app_with_crawler.py", "src/services/app_with_crawler.py"),
    ],
}

IMPORT_UPDATES = {
    # 爬虫导入
    'from smart_crawler import': 'from src.crawlers import SmartCrawler',
    'from pinecone_crawler import': 'from src.crawlers import PineconeJobCrawler',
    'from persistent_crawler import': 'from src.crawlers import PersistentCrawler',
    'from hot_jobs_analyzer import': 'from src.tools import HotJobsAnalyzer',
    'from src.tools.env_detector import': 'from src.tools import get_browser_config, is_production',
    'from job_search_tool import': 'from src.tools import JobSearchTool',
    'from job_hunter_crew import': 'from src.agents import JobHunterCrew',
    # 相对导入更新
    'from .env_detector import': 'from ..tools.env_detector import',
    'from .hot_jobs_analyzer import': 'from ..tools.hot_jobs_analyzer import',
    'from .job_search_tool import': 'from ..tools.job_search_tool import',
}

def copy_and_organize_files(root_dir="."):
    """复制并整理文件"""
    root_path = Path(root_dir)
    
    print("🚀 开始整合 job_hunter 文件结构...")
    print("="*50)
    
    for category, files in FILE_MAPPINGS.items():
        if category == "tools" and files[0][1] == "src/tools/env_detector.py":
            # env_detector.py 已创建，跳过
            print(f"✓ {category}: env_detector.py 已存在")
            continue
            
        for src_file, dest_file in files:
            src_path = root_path / src_file
            dest_path = root_path / dest_file
            
            # 检查源文件是否存在
            if not src_path.exists():
                print(f"⚠️  {category}: {src_file} 不存在，跳过")
                continue
            
            # 创建目标文件夹
            dest_path.parent.mkdir(parents=True, exist_ok=True)
            
            try:
                # 复制文件
                shutil.copy2(src_path, dest_path)
                print(f"✓ {category}: {src_file} → {dest_file}")
            except Exception as e:
                print(f"✗ {category}: {src_file} 复制失败 - {e}")
    
    print("="*50)
    print("✅ 文件整合完成！")
    print("\n下一步:")
    print("1. 更新导入语句")
    print("2. 测试应用")
    print("3. 删除根目录旧文件")

def update_imports_in_file(file_path):
    """更新单个文件的导入语句"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 记录是否有修改
        modified = False
        
        for old_import, new_import in IMPORT_UPDATES.items():
            if old_import in content:
                content = content.replace(old_import, new_import)
                modified = True
        
        if modified:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"错误: 处理 {file_path} 时失败 - {e}")
        return False

if __name__ == "__main__":
    copy_and_organize_files()
    print("\n✨ 整合脚本完成！")
