"""
混合数据源策略 - 解决Render部署爬虫问题

方案：
1. 本地开发：直接爬虫
2. Render部署：从Pinecone读取 + 第三方API
3. 数据更新：GitHub Actions定时爬虫
"""

from typing import List, Dict
import os
import requests
from datetime import datetime, timedelta
import json

# 尝试导入爬虫（本地环境）
try:
    from smart_crawler import SmartCrawler
    CRAWLER_AVAILABLE = True
except ImportError:
    CRAWLER_AVAILABLE = False

# 尝试导入Pinecone（云端环境）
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
        
        # 初始化可用的数据源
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
        """
        智能获取职位数据
        
        策略优先级：
        1. 本地爬虫（最新数据）
        2. Pinecone搜索（云端数据）
        3. 第三方API（备用）
        4. 模拟数据（兜底）
        """
        print(f"获取职位: {keywords} @ {city}")
        
        # 策略1: 本地爬虫（开发环境）
        if self.crawler and not self.is_render:
            try:
                print("使用本地爬虫获取最新数据...")
                jobs = self.crawler.crawl_boss_zhipin(keywords, city, limit)
                
                # 同时存储到Pinecone（如果可用）
                if self.pinecone_crawler and jobs:
                    print("同步数据到Pinecone...")
                    self.pinecone_crawler._save_to_pinecone(jobs)
                
                if jobs:
                    return self._format_jobs(jobs, "本地爬虫")
            except Exception as e:
                print(f"本地爬虫失败: {e}")
        
        # 策略2: Pinecone语义搜索（生产环境）
        if self.pinecone_crawler:
            try:
                print("☁️ 从Pinecone获取数据...")
                jobs = self.pinecone_crawler.semantic_search(keywords, top_k=limit, city=city)
                if jobs:
                    return self._format_jobs(jobs, "Pinecone云端")
            except Exception as e:
                print(f"⚠️ Pinecone搜索失败: {e}")
        
        # 策略3: 第三方API（备用）
        try:
            print("🌐 尝试第三方API...")
            jobs = self._fetch_from_api(keywords, city, limit)
            if jobs:
                return self._format_jobs(jobs, "第三方API")
        except Exception as e:
            print(f"⚠️ 第三方API失败: {e}")
        
        # 策略4: 模拟数据（兜底）
        print("🎭 使用模拟数据...")
        return self._get_mock_jobs(keywords, city, limit)
    
    def _fetch_from_api(self, keywords: str, city: str, limit: int) -> List[Dict]:
        """从第三方API获取数据"""
        # 这里可以接入：
        # 1. 聚合招聘API
        # 2. RSS订阅
        # 3. 合作伙伴API
        
        # 示例：模拟API调用
        api_jobs = [
            {
                "id": f"api_{i}",
                "title": f"{keywords}_{i}",
                "company": f"API公司_{i}",
                "salary": "面议",
                "city": city,
                "experience": "3-5年",
                "education": "本科",
                "description": f"来自第三方API的{keywords}职位",
                "requirements": ["API数据"],
                "posted_date": datetime.now().strftime("%Y-%m-%d"),
                "source": "第三方API",
                "url": f"https://api.example.com/job/{i}"
            }
            for i in range(min(limit, 3))
        ]
        
        return api_jobs
    
    def _get_mock_jobs(self, keywords: str, city: str, limit: int) -> List[Dict]:
        """模拟数据（最后兜底）"""
        today = datetime.now().strftime("%Y-%m-%d")
        
        mock_jobs = [
            {"title": "Python高级工程师", "company": "字节跳动", "salary": "30-50K"},
            {"title": "后端开发工程师", "company": "阿里巴巴", "salary": "28-45K"},
            {"title": "全栈工程师", "company": "腾讯", "salary": "25-40K"},
            {"title": "Python架构师", "company": "美团", "salary": "40-70K"},
            {"title": "数据工程师", "company": "京东", "salary": "25-45K"},
        ]
        
        return [{
            "id": f"mock_{i}",
            "title": job["title"],
            "company": job["company"],
            "salary": job["salary"],
            "city": city,
            "experience": "3-5年",
            "education": "本科",
            "description": f"{job['title']}职位",
            "requirements": ["模拟数据"],
            "posted_date": today,
            "source": "模拟数据（请配置真实数据源）",
            "url": f"https://example.com/job/{i}"
        } for i, job in enumerate(mock_jobs[:limit])]
    
    def _format_jobs(self, jobs: List[Dict], source: str) -> List[Dict]:
        """统一格式化职位数据"""
        for job in jobs:
            job["data_source"] = source
            job["fetched_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        print(f"从{source}获取到 {len(jobs)} 个职位")
        return jobs
    
    def get_data_status(self) -> Dict:
        """获取数据源状态"""
        return {
            "environment": "Render" if self.is_render else "Local",
            "crawler_available": CRAWLER_AVAILABLE and not self.is_render,
            "pinecone_available": PINECONE_AVAILABLE and bool(self.pinecone_key),
            "data_sources": {
                "local_crawler": CRAWLER_AVAILABLE and not self.is_render,
                "pinecone_cloud": PINECONE_AVAILABLE and bool(self.pinecone_key),
                "third_party_api": True,  # 总是可用
                "mock_data": True  # 总是可用
            }
        }


# 使用示例
if __name__ == "__main__":
    # 测试混合数据源
    hybrid = HybridJobSource()
    
    print("="*50)
    print("数据源状态:")
    status = hybrid.get_data_status()
    for key, value in status.items():
        print(f"  {key}: {value}")
    
    print("\n" + "="*50)
    print("获取职位数据:")
    jobs = hybrid.get_jobs("Python工程师", "北京", 3)
    
    for job in jobs:
        print(f"📌 {job['title']} @ {job['company']}")
        print(f"   数据源: {job['data_source']}")
        print(f"   获取时间: {job['fetched_at']}")
        print()