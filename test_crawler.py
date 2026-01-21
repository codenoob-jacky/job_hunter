"""
爬虫功能测试 - 展示完整的职位搜索功能
"""

from smart_crawler import SmartCrawler
import json
from datetime import datetime

def test_crawler():
    """测试爬虫功能"""
    print("="*60)
    print("AI求职助手 - 爬虫测试")
    print("="*60)
    
    # 创建爬虫
    crawler = SmartCrawler()
    
    # 测试不同关键词
    test_cases = [
        {"keywords": "Python工程师", "city": "北京", "limit": 3},
        {"keywords": "前端开发", "city": "北京", "limit": 2},
        {"keywords": "Java工程师", "city": "上海", "limit": 2},
    ]
    
    all_jobs = []
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n测试 {i}: {case['keywords']} @ {case['city']}")
        print("-" * 40)
        
        try:
            jobs = crawler.crawl_boss_zhipin(
                keywords=case['keywords'],
                city=case['city'],
                limit=case['limit']
            )
            
            if jobs:
                print(f"成功爬取 {len(jobs)} 个职位:")
                for j, job in enumerate(jobs, 1):
                    print(f"  {j}. {job['title']}")
                    print(f"     公司: {job['company']}")
                    print(f"     薪资: {job['salary']}")
                    print(f"     链接: {job['url'][:50]}...")
                    print()
                
                all_jobs.extend(jobs)
            else:
                print("未找到职位")
                
        except Exception as e:
            print(f"爬取失败: {e}")
    
    # 统计结果
    print("="*60)
    print("爬取统计")
    print("="*60)
    print(f"总职位数: {len(all_jobs)}")
    
    if all_jobs:
        # 按公司统计
        companies = {}
        for job in all_jobs:
            company = job['company']
            if company in companies:
                companies[company] += 1
            else:
                companies[company] = 1
        
        print(f"涉及公司: {len(companies)} 家")
        print("公司分布:")
        for company, count in companies.items():
            print(f"  - {company}: {count} 个职位")
        
        # 保存到文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"jobs_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(all_jobs, f, ensure_ascii=False, indent=2)
        
        print(f"\n数据已保存到: {filename}")
    
    print("\n测试完成!")
    return all_jobs

def simulate_job_matching(jobs, resume_keywords):
    """模拟职位匹配"""
    print("\n" + "="*60)
    print("模拟职位匹配")
    print("="*60)
    print(f"简历关键词: {', '.join(resume_keywords)}")
    print()
    
    matched_jobs = []
    
    for job in jobs:
        score = 0
        reasons = []
        
        # 简单的关键词匹配
        job_text = f"{job['title']} {job['company']} {job['description']}".lower()
        
        for keyword in resume_keywords:
            if keyword.lower() in job_text:
                score += 20
                reasons.append(f"匹配关键词: {keyword}")
        
        # 薪资加分
        if "k" in job['salary'].lower():
            score += 10
            reasons.append("薪资明确")
        
        if score > 0:
            matched_jobs.append({
                "job": job,
                "score": score,
                "reasons": reasons
            })
    
    # 按分数排序
    matched_jobs.sort(key=lambda x: x['score'], reverse=True)
    
    print(f"匹配到 {len(matched_jobs)} 个职位:")
    for i, match in enumerate(matched_jobs[:5], 1):  # 只显示前5个
        job = match['job']
        print(f"\n{i}. {job['title']} @ {job['company']}")
        print(f"   匹配度: {match['score']} 分")
        print(f"   匹配原因: {', '.join(match['reasons'])}")
        print(f"   薪资: {job['salary']}")
    
    return matched_jobs

if __name__ == "__main__":
    # 测试爬虫
    jobs = test_crawler()
    
    # 模拟简历匹配
    if jobs:
        resume_keywords = ["Python", "后端", "开发", "工程师"]
        matched_jobs = simulate_job_matching(jobs, resume_keywords)
        
        print(f"\n为您推荐 {min(3, len(matched_jobs))} 个最匹配的职位!")