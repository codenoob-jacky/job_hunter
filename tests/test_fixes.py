"""
测试爬虫修复 - 验证三个bug修复后的表现
"""

import asyncio
from datetime import datetime
from src.crawlers.multi_site_crawler import MultiSiteCrawler

async def test_crawler_fixes():
    """测试爬虫修复"""
    
    print("="*70)
    print("🧪 开始测试爬虫修复")
    print("="*70)
    print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    # 初始化爬虫
    crawler = MultiSiteCrawler()
    
    print("📋 测试计划:")
    print("  1️⃣ 检查初始化是否正确 (uploaded_job_ids, session_jobs)")
    print("  2️⃣ 第一次爬取 - 期望约15个职位")
    print("  3️⃣ 第二次爬取同一网站 - 检查是否有重复")
    print("  4️⃣ 验证所有URL都不是 example.com")
    print("  5️⃣ 验证职位ID是否唯一（基于URL哈希）\n")
    
    # ✅ 测试1: 检查初始化
    print("🔍 测试1: 检查爬虫初始化")
    print(f"  - uploaded_job_ids 已初始化: {isinstance(crawler.uploaded_job_ids, set)}")
    print(f"  - session_jobs 已初始化: {isinstance(crawler.session_jobs, list)}")
    print(f"  - 初始缓存大小: {len(crawler.uploaded_job_ids)}")
    print(f"  ✅ 初始化检查完成\n")
    
    # ✅ 测试2: 第一次爬取
    print("🔍 测试2: 第一次爬取")
    print(f"  目标: Boss直聘")
    print(f"  开始时间: {datetime.now().strftime('%H:%M:%S')}")
    
    start_time = datetime.now()
    await crawler.crawl_next_site()
    elapsed = (datetime.now() - start_time).total_seconds()
    
    print(f"  完成时间: {datetime.now().strftime('%H:%M:%S')} (耗时 {elapsed:.1f}秒)")
    print(f"  本地缓存: {len(crawler.uploaded_job_ids)} 个职位ID")
    print(f"  会话职位: {len(crawler.session_jobs)} 个职位")
    
    if crawler.session_jobs:
        print(f"\n  前3个职位检查:")
        for i, job in enumerate(crawler.session_jobs[:3]):
            url = job.get('url', 'N/A')
            title = job.get('title', 'N/A')
            
            # 检查URL是否包含example.com
            has_example = 'example.com' in url if url else False
            
            print(f"    {i+1}. {title[:20]}")
            print(f"       URL: {url[:50]}")
            print(f"       ⚠️ 包含example.com" if has_example else f"       ✅ URL有效")
    
    print(f"  ✅ 第一次爬取完成\n")
    
    # ✅ 测试3: 第二次爬取 (延迟后爬取，轮转会回到同一网站)
    print("🔍 测试3: 切换到其他网站再返回")
    first_cache_size = len(crawler.uploaded_job_ids)
    
    # 快速切换其他网站几次
    for i in range(3):
        print(f"  {i+1}. 切换到网站 {i+1}")
        await crawler.crawl_next_site()
    
    print(f"  缓存大小变化: {first_cache_size} → {len(crawler.uploaded_job_ids)}")
    print(f"  缓存增长: {len(crawler.uploaded_job_ids) - first_cache_size} 个新职位")
    print(f"  ✅ 网站轮转完成\n")
    
    # ✅ 测试4: 数据完整性检查
    print("🔍 测试4: 数据完整性检查")
    
    # 检查URL有效性
    invalid_urls = 0
    valid_urls = 0
    
    for job in crawler.session_jobs:
        url = job.get('url', '')
        if url:
            if 'example.com' in url:
                invalid_urls += 1
            else:
                valid_urls += 1
    
    print(f"  总职位数: {len(crawler.session_jobs)}")
    print(f"  有效URL: {valid_urls}")
    print(f"  无效URL (example.com): {invalid_urls}")
    print(f"  ✅ 有效率: {valid_urls}/{len(crawler.session_jobs)} = {100*valid_urls/len(crawler.session_jobs) if crawler.session_jobs else 0:.1f}%\n")
    
    # ✅ 测试5: 职位ID唯一性
    print("🔍 测试5: 职位ID唯一性检查")
    
    job_ids = []
    duplicate_ids = 0
    
    for job in crawler.session_jobs:
        job_id = job.get('id', '')
        if job_id in job_ids:
            duplicate_ids += 1
        job_ids.append(job_id)
    
    print(f"  总职位: {len(crawler.session_jobs)}")
    print(f"  唯一ID: {len(set(job_ids))}")
    print(f"  重复ID: {duplicate_ids}")
    print(f"  ✅ 唯一性: {'✅ 通过' if duplicate_ids == 0 else '❌ 失败'}\n")
    
    # 总结
    print("="*70)
    print("📊 测试总结")
    print("="*70)
    print(f"爬取职位总数: {len(crawler.session_jobs)}")
    print(f"本地缓存: {len(crawler.uploaded_job_ids)} 个ID")
    print(f"总累计上传: {crawler.total_jobs}")
    print(f"URL有效率: {100*valid_urls/len(crawler.session_jobs) if crawler.session_jobs else 0:.1f}%")
    print(f"ID唯一性: {'✅ 通过' if duplicate_ids == 0 else '❌ 失败'}")
    print("="*70 + "\n")
    
    return {
        "total_jobs": len(crawler.session_jobs),
        "valid_urls": valid_urls,
        "invalid_urls": invalid_urls,
        "duplicate_ids": duplicate_ids,
        "success": invalid_urls == 0 and duplicate_ids == 0
    }

if __name__ == "__main__":
    result = asyncio.run(test_crawler_fixes())
    print(f"🎯 测试结果: {'✅ 成功' if result['success'] else '❌ 失败'}")
