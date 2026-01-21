"""
简化版职位详情测试
"""

from smart_crawler import SmartCrawler
import json

def test_simple():
    """简化测试"""
    print("测试职位详情获取...")
    
    crawler = SmartCrawler()
    
    # 获取带详情的职位信息
    jobs = crawler.crawl_with_details("Python工程师", "北京", limit=1)
    
    print(f"成功获取 {len(jobs)} 个职位")
    
    if jobs:
        job = jobs[0]
        print(f"职位: {job['title']}")
        print(f"公司: {job['company']}")
        print(f"薪资: {job['salary']}")
        
        # 检查是否获取到详情
        if job.get('full_description'):
            print("成功获取职位详情")
            print(f"描述长度: {len(job['full_description'])} 字符")
        else:
            print("未获取到职位详情")
        
        if job.get('required_skills'):
            print(f"技能数量: {len(job['required_skills'])}")
            print(f"技能列表: {job['required_skills']}")
        
        # 保存到文件
        with open('job_detail_test.json', 'w', encoding='utf-8') as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)
        
        print("数据已保存到 job_detail_test.json")

if __name__ == "__main__":
    test_simple()