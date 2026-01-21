"""
混合数据源策略 - 解决Render部署爬虫问题
"""

from typing import List, Dict
import os
from datetime import datetime

# 尝试导入爬虫
try:
    from smart_crawler import SmartCrawler
    CRAWLER_AVAILABLE = True
except ImportError:
    CRAWLER_AVAILABLE = False

# 尝试导入Pinecone
try:
    from pinecone_crawler import PineconeJobCrawler
    PINECONE_AVAILABLE = True
except ImportError:
    PINECONE_AVAILABLE = False

class HybridJobSource:
    """混合职位数据源"""
    
    def __init__(self, pinecone_api_key: str = None, dashscope_api_key: str = None):
        self.is_render = os.getenv("RENDER") == "true"
        self.pinecone_key = pinecone_api_key or os.getenv("PINECONE_API_KEY")
        self.dashscope_key = dashscope_api_key or os.getenv("DASHSCOPE_API_KEY")
        
        self.crawler = None
        self.pinecone_crawler = None
        
        if CRAWLER_AVAILABLE and not self.is_render:
            self.crawler = SmartCrawler()
            print("本地爬虫已启用")
        
        if PINECONE_AVAILABLE and self.pinecone_key:
            self.pinecone_crawler = PineconeJobCrawler(
                pinecone_api_key=self.pinecone_key,
                dashscope_api_key=self.dashscope_key
            )
            print("Pinecone云端数据已启用")
    
    def get_jobs(self, keywords: str, city: str = "北京", limit: int = 5) -> List[Dict]:
        """智能获取职位数据"""
        print(f"获取职位: {keywords} @ {city}")
        
        # 策略1: 本地爬虫
        if self.crawler and not self.is_render:
            try:
                print("使用本地爬虫获取最新数据...")
                jobs = self.crawler.crawl_boss_zhipin(keywords, city, limit)
                
                if self.pinecone_crawler and jobs:
                    print("同步数据到Pinecone...")
                    self.pinecone_crawler._save_to_pinecone(jobs)
                
                if jobs:
                    return self._format_jobs(jobs, "本地爬虫")
            except Exception as e:
                print(f"本地爬虫失败: {e}")
        
        # 策略2: Pinecone搜索
        if self.pinecone_crawler:
            try:
                print("从Pinecone获取数据...")
                jobs = self.pinecone_crawler.semantic_search(keywords, top_k=limit, city=city)
                if jobs:
                    return self._format_jobs(jobs, "Pinecone云端")
            except Exception as e:
                print(f"Pinecone搜索失败: {e}")
        
        # 策略3: 提供搜索URL
        print("提供搜索链接...")
        return self._get_search_urls(keywords, city, limit)
    
    def _get_search_urls(self, keywords: str, city: str, limit: int) -> List[Dict]:
        """提供搜索URL而不是模拟数据"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        # 主要招聘网站搜索链接
        search_sites = [
            {
                "title": f"在Boss直聘搜索: {keywords}",
                "company": "Boss直聘",
                "salary": "点击查看",
                "url": f"https://www.zhipin.com/web/geek/job?query={keywords}&city=101010100"
            },
            {
                "title": f"在拉勾网搜索: {keywords}", 
                "company": "拉勾网",
                "salary": "点击查看",
                "url": f"https://www.lagou.com/jobs/list_{keywords}?city={city}"
            },
            {
                "title": f"在猎聘网搜索: {keywords}",
                "company": "猎聘网", 
                "salary": "点击查看",
                "url": f"https://www.liepin.com/zhaopin/?key={keywords}"
            }
        ]
        
        return [{
            "id": f"search_{i}",
            "title": site["title"],
            "company": site["company"],
            "salary": site["salary"],
            "city": city,
            "experience": "请查看详情",
            "education": "请查看详情", 
            "description": f"暂无缓存数据，请点击链接到{site['company']}搜索最新{keywords}职位",
            "requirements": ["点击链接查看详情"],
            "posted_date": today,
            "source": f"{site['company']}搜索链接",
            "url": site["url"]
        } for i, site in enumerate(search_sites[:limit])]
    
    def _format_jobs(self, jobs: List[Dict], source: str) -> List[Dict]:
        """格式化职位数据"""
        for job in jobs:
            job["data_source"] = source
            job["fetched_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"从{source}获取到 {len(jobs)} 个职位")
        return jobs

if __name__ == "__main__":
    hybrid = HybridJobSource()
    jobs = hybrid.get_jobs("Python工程师", "北京", 3)
    
    for job in jobs:
        print(f"{job['title']} @ {job['company']}")
        print(f"   数据源: {job['data_source']}")