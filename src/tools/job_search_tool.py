import requests
from typing import List, Dict
from datetime import datetime
import json
import os

# 尝试导入混合数据源
try:
    from hybrid_job_source import HybridJobSource
    HYBRID_AVAILABLE = True
except ImportError:
    HYBRID_AVAILABLE = False

# 尝试导入爬虫（如果安装了playwright）
try:
    from real_crawler import JobCrawler
    CRAWLER_AVAILABLE = True
except ImportError:
    CRAWLER_AVAILABLE = False
    print("Playwright未安装，使用模拟数据。安装: pip install playwright && playwright install")

class JobSearchTool:
    """职位搜索工具 - 混合数据源版本"""
    
    def __init__(self):
        # 优先使用混合数据源
        if HYBRID_AVAILABLE:
            self.hybrid_source = HybridJobSource(
                pinecone_api_key=os.getenv("PINECONE_API_KEY"),
                dashscope_api_key=os.getenv("DASHSCOPE_API_KEY")
            )
            print("混合数据源已启用")
        else:
            self.hybrid_source = None
            
        # 降级到传统爬虫
        if CRAWLER_AVAILABLE:
            self.crawler = JobCrawler()
            print("爬虫已启用，将获取真实职位数据")
        else:
            self.crawler = None
            print("爬虫未启用，使用模拟数据")
    
    def search_jobs(self, keywords: str, city: str = "北京", limit: int = 5) -> List[Dict]:
        """
        搜索最新职位 - 智能数据源选择
        
        Args:
            keywords: 搜索关键词（如"Python工程师"）
            city: 城市
            limit: 返回数量
        
        Returns:
            职位列表
        """
        # 方案1: 使用混合数据源（推荐）
        if self.hybrid_source:
            try:
                return self.hybrid_source.get_jobs(keywords, city, limit)
            except Exception as e:
                print(f"混合数据源失败: {e}，降级到传统方案")
        
        # 方案2: 使用传统爬虫
        if CRAWLER_AVAILABLE and self.crawler:
            try:
                jobs = self.crawler.search_from_db(keywords, city, days=7)
                
                if len(jobs) < limit:
                    print(f"数据库数据不足，开始实时爬取...")
                    fresh_jobs = self.crawler.crawl_boss_zhipin(keywords, city, limit)
                    jobs.extend(fresh_jobs)
                
                seen = set()
                unique_jobs = []
                for job in jobs:
                    if job['id'] not in seen:
                        seen.add(job['id'])
                        unique_jobs.append(job)
                
                return unique_jobs[:limit]
                
            except Exception as e:
                print(f"爬虫失败: {e}，使用模拟数据")
        
        # 方案3: 使用模拟数据
        return self._get_mock_jobs(keywords, city, limit)
    
    def _search_via_api(self, keywords: str, city: str, limit: int) -> List[Dict]:
        """
        通过API搜索（需要申请API Key）
        
        可用API：
        1. 天眼查招聘API
        2. 企查查招聘API
        3. 自建爬虫服务
        """
        try:
            # 示例：调用自建爬虫服务
            # response = requests.get(
            #     "http://your-crawler-service.com/api/jobs",
            #     params={"keywords": keywords, "city": city, "limit": limit},
            #     timeout=10
            # )
            # return response.json()["data"]
            
            return []  # 暂未实现
        except Exception as e:
            print(f"API搜索失败: {e}")
            return []
    
    def _get_mock_jobs(self, keywords: str, city: str, limit: int) -> List[Dict]:
        """
        模拟数据（带真实时间戳）
        生产环境应替换为真实数据
        """
        today = datetime.now().strftime("%Y-%m-%d")
        
        # 根据关键词生成相关职位
        job_templates = {
            "Python": [
                {"title": "Python高级工程师", "company": "字节跳动", "salary": "30-50K"},
                {"title": "后端开发工程师", "company": "阿里巴巴", "salary": "28-45K"},
                {"title": "全栈工程师", "company": "腾讯", "salary": "25-40K"},
                {"title": "Python架构师", "company": "美团", "salary": "40-70K"},
                {"title": "数据工程师", "company": "京东", "salary": "25-45K"},
            ],
            "前端": [
                {"title": "前端开发工程师", "company": "字节跳动", "salary": "25-40K"},
                {"title": "React开发", "company": "阿里巴巴", "salary": "28-45K"},
                {"title": "前端架构师", "company": "腾讯", "salary": "35-60K"},
            ],
            "Java": [
                {"title": "Java高级工程师", "company": "阿里巴巴", "salary": "30-50K"},
                {"title": "后端架构师", "company": "腾讯", "salary": "40-70K"},
                {"title": "微服务开发", "company": "美团", "salary": "28-48K"},
            ]
        }
        
        # 匹配关键词
        matched_jobs = []
        for key, jobs in job_templates.items():
            if key.lower() in keywords.lower():
                matched_jobs = jobs
                break
        
        # 如果没匹配到，使用默认
        if not matched_jobs:
            matched_jobs = job_templates["Python"]
        
        # 构造完整职位信息
        result = []
        for i, job in enumerate(matched_jobs[:limit]):
            result.append({
                "id": f"job_{i+1}",
                "title": job["title"],
                "company": job["company"],
                "salary": job["salary"],
                "city": city,
                "experience": "3-5年",
                "education": "本科",
                "description": f"负责{job['title']}相关工作，要求熟悉相关技术栈",
                "requirements": [
                    "3年以上相关工作经验",
                    "熟悉主流技术栈",
                    "良好的团队协作能力"
                ],
                "posted_date": today,
                "source": "模拟数据（请接入真实API）",
                "url": f"https://example.com/job/{i+1}"
            })
        
        return result


class JobCrawlerTool:
    """职位爬虫工具 - 实时爬取招聘网站"""
    
    def crawl_boss_zhipin(self, keywords: str, city: str = "北京") -> List[Dict]:
        """
        爬取Boss直聘（需要处理反爬）
        
        注意：
        1. 需要设置User-Agent
        2. 可能需要代理IP
        3. 需要解析动态加载的内容
        """
        # 实际实现需要使用 Selenium 或 Playwright
        # 这里仅提供思路
        pass
    
    def crawl_lagou(self, keywords: str, city: str = "北京") -> List[Dict]:
        """爬取拉勾网"""
        pass


class JobDatabaseTool:
    """职位数据库工具 - 缓存和管理职位数据"""
    
    def __init__(self, db_path: str = "jobs.db"):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """初始化数据库"""
        # 使用 SQLite 存储职位
        # CREATE TABLE jobs (id, title, company, salary, city, posted_date, ...)
        pass
    
    def save_jobs(self, jobs: List[Dict]):
        """保存职位到数据库"""
        pass
    
    def search_jobs(self, keywords: str, city: str = None, days: int = 7) -> List[Dict]:
        """
        从数据库搜索职位
        
        Args:
            keywords: 关键词
            city: 城市
            days: 最近N天的职位
        """
        pass
    
    def update_jobs(self):
        """定时更新职位数据"""
        # 可以用 APScheduler 定时执行
        pass


# 使用示例
if __name__ == "__main__":
    tool = JobSearchTool()
    
    # 搜索职位
    jobs = tool.search_jobs("Python工程师", "北京", limit=5)
    
    print(f"找到 {len(jobs)} 个职位：\n")
    for job in jobs:
        print(f"📌 {job['title']} @ {job['company']}")
        print(f"   💰 {job['salary']} | 📍 {job['city']}")
        print(f"   📅 发布时间: {job['posted_date']}")
        print(f"   🔗 {job['url']}\n")
