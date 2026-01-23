"""
集成 Pinecone 的职位搜索工具

优势：
1. 语义搜索：理解用户意图
2. 云端存储：不依赖本地
3. 实时更新：爬虫 → Pinecone → 搜索
"""

from typing import List, Dict
import os

# 尝试导入 Pinecone 爬虫
try:
    from pinecone_crawler import PineconeJobCrawler
    PINECONE_AVAILABLE = True
except ImportError:
    PINECONE_AVAILABLE = False
    print("⚠️ Pinecone未安装，使用模拟数据。安装: pip install pinecone-client")

class JobSearchTool:
    """职位搜索工具（Pinecone版）"""
    
    def __init__(self, pinecone_api_key: str = None, dashscope_api_key: str = None):
        if PINECONE_AVAILABLE and pinecone_api_key:
            self.crawler = PineconeJobCrawler(
                pinecone_api_key=pinecone_api_key,
                dashscope_api_key=dashscope_api_key or os.getenv("DASHSCOPE_API_KEY")
            )
            print("✅ Pinecone 已启用，支持语义搜索")
        else:
            self.crawler = None
            print("⚠️ 使用模拟数据")
    
    def search_jobs(self, keywords: str, city: str = "北京", limit: int = 5) -> List[Dict]:
        """
        搜索职位
        
        流程：
        1. 先从 Pinecone 语义搜索
        2. 如果结果不足，实时爬取
        3. 新数据自动存入 Pinecone
        """
        if self.crawler:
            try:
                # 1. 语义搜索现有数据
                jobs = self.crawler.semantic_search(keywords, top_k=limit, city=city)
                
                # 2. 如果数据不足，实时爬取
                if len(jobs) < limit:
                    print(f"🔍 数据不足，开始实时爬取...")
                    fresh_jobs = self.crawler.crawl_boss_zhipin(keywords, city, limit)
                    
                    # 再次搜索（包含新数据）
                    jobs = self.crawler.semantic_search(keywords, top_k=limit, city=city)
                
                return jobs
                
            except Exception as e:
                print(f"⚠️ Pinecone搜索失败: {e}")
        
        # 降级：使用模拟数据
        return self._get_mock_jobs(keywords, city, limit)
    
    def _get_mock_jobs(self, keywords: str, city: str, limit: int) -> List[Dict]:
        """模拟数据（兜底方案）"""
        from datetime import datetime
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
            "requirements": ["3年以上经验", "本科学历"],
            "posted_date": today,
            "source": "模拟数据",
            "url": f"https://example.com/job/{i}"
        } for i, job in enumerate(mock_jobs[:limit])]


# 使用示例
if __name__ == "__main__":
    # 配置
    PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
    DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY")
    
    tool = JobSearchTool(
        pinecone_api_key=PINECONE_API_KEY,
        dashscope_api_key=DASHSCOPE_API_KEY
    )
    
    # 搜索
    jobs = tool.search_jobs("Python后端开发", "北京", 5)
    
    for job in jobs:
        print(f"\n📌 {job['title']} @ {job['company']}")
        print(f"   💰 {job['salary']}")
        if 'similarity_score' in job:
            print(f"   🎯 匹配度: {job['similarity_score']:.2f}")
