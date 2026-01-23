"""
爬虫数据验证工具 - 本地测试不上传Pinecone
"""

from multi_site_crawler import MultiSiteCrawler
import json
from datetime import datetime

def test_single_site(site_name: str, limit: int = 5):
    """测试单个站点"""
    crawler = MultiSiteCrawler()
    
    print(f"=== 测试 {site_name} ===")
    
    # 找到对应站点
    site_config = None
    for site in crawler.sites:
        if site["name"] == site_name:
            site_config = site
            break
    
    if not site_config:
        print(f"未找到站点: {site_name}")
        return []
    
    # 测试爬取
    try:
        jobs = site_config["crawler"]("Python工程师", "北京", limit)
        
        print(f"爬取结果: {len(jobs)} 个职位")
        print("-" * 40)
        
        for i, job in enumerate(jobs, 1):
            print(f"{i}. {job['title']}")
            print(f"   公司: {job['company']}")
            print(f"   薪资: {job['salary']}")
            print(f"   来源: {job['source']}")
            print(f"   URL: {job['url'][:50]}...")
            print()
        
        return jobs
        
    except Exception as e:
        print(f"爬取失败: {e}")
        return []

def test_all_sites():
    """测试所有站点"""
    crawler = MultiSiteCrawler()
    all_results = {}
    
    for site in crawler.sites:
        site_name = site["name"]
        print(f"\n{'='*50}")
        print(f"测试站点: {site_name}")
        print(f"{'='*50}")
        
        jobs = test_single_site(site_name, 3)  # 每个站点测试3个
        all_results[site_name] = {
            "count": len(jobs),
            "jobs": jobs,
            "success": len(jobs) > 0
        }
    
    # 汇总结果
    print(f"\n{'='*50}")
    print("测试汇总")
    print(f"{'='*50}")
    
    total_jobs = 0
    success_sites = 0
    
    for site_name, result in all_results.items():
        status = "✅ 成功" if result["success"] else "❌ 失败"
        print(f"{site_name}: {status} ({result['count']} 个职位)")
        total_jobs += result["count"]
        if result["success"]:
            success_sites += 1
    
    print(f"\n总计: {success_sites}/{len(crawler.sites)} 个站点成功")
    print(f"总职位: {total_jobs} 个")
    
    # 保存详细结果
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"crawler_test_{timestamp}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)
    
    print(f"详细结果已保存: {filename}")
    
    return all_results

def validate_data_quality(jobs):
    """验证数据质量"""
    if not jobs:
        return
    
    print(f"\n数据质量检查:")
    print(f"- 总数量: {len(jobs)}")
    
    # 检查必填字段
    valid_jobs = 0
    for job in jobs:
        if job.get('title') and job.get('company') and job.get('salary'):
            valid_jobs += 1
    
    print(f"- 有效职位: {valid_jobs}/{len(jobs)} ({valid_jobs/len(jobs)*100:.1f}%)")
    
    # 检查重复
    titles = [job['title'] for job in jobs]
    unique_titles = len(set(titles))
    print(f"- 职位去重: {unique_titles}/{len(titles)} ({unique_titles/len(titles)*100:.1f}%)")
    
    # 检查薪资信息
    salary_info = sum(1 for job in jobs if job['salary'] != '面议')
    print(f"- 薪资明确: {salary_info}/{len(jobs)} ({salary_info/len(jobs)*100:.1f}%)")

if __name__ == "__main__":
    print("多站点爬虫测试工具")
    print("=" * 50)
    
    choice = input("选择测试模式 (1=单站点, 2=全部站点): ")
    
    if choice == "1":
        site_name = input("输入站点名称 (Boss直聘/智联招聘/51job/拉勾网): ")
        jobs = test_single_site(site_name, 5)
        validate_data_quality(jobs)
    else:
        results = test_all_sites()
        
        # 验证每个站点的数据质量
        for site_name, result in results.items():
            if result["jobs"]:
                print(f"\n{site_name} 数据质量:")
                validate_data_quality(result["jobs"])