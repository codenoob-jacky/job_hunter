"""
测试职位详情获取功能
"""

from smart_crawler import SmartCrawler
import json

def test_job_details():
    """测试获取职位详情"""
    print("="*60)
    print("测试职位详情获取功能")
    print("="*60)
    
    crawler = SmartCrawler()
    
    # 获取带详情的职位信息
    jobs = crawler.crawl_with_details("Python工程师", "北京", limit=2)
    
    print(f"\n成功获取 {len(jobs)} 个职位的详细信息:")
    
    for i, job in enumerate(jobs, 1):
        print(f"\n{'='*40}")
        print(f"职位 {i}: {job['title']}")
        print(f"{'='*40}")
        print(f"公司: {job['company']}")
        print(f"薪资: {job['salary']}")
        print(f"链接: {job['url']}")
        
        # 显示详细信息
        if job.get('full_description'):
            print(f"\n职位描述:")
            desc = job['full_description']
            # 移除特殊字符防止编码错误
            desc = desc.replace('\u2022', '-').replace('\u00b7', '-')
            print(desc[:300] + "..." if len(desc) > 300 else desc)
        
        if job.get('required_skills'):
            print(f"\n技能要求:")
            for skill in job['required_skills']:
                print(f"  - {skill}")
        
        if job.get('detailed_requirements'):
            print(f"\n详细要求:")
            for req in job['detailed_requirements']:
                print(f"  - {req}")
    
    # 保存详细数据
    with open('jobs_with_details.json', 'w', encoding='utf-8') as f:
        json.dump(jobs, f, ensure_ascii=False, indent=2)
    
    print(f"\n详细数据已保存到: jobs_with_details.json")
    print("测试完成!")

if __name__ == "__main__":
    test_job_details()