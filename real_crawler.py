"""
免费爬虫方案 - 实时获取招聘信息

技术栈：
- Playwright: 浏览器自动化（绕过反爬）
- BeautifulSoup: HTML解析
- SQLite: 本地存储
- APScheduler: 定时更新

安装依赖：
pip install playwright beautifulsoup4 apscheduler
playwright install chromium
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict
import sqlite3
import json
import time
import random

class JobCrawler:
    """招聘信息爬虫"""
    
    def __init__(self, db_path: str = "jobs.db"):
        self.db_path = db_path
        self._init_database()
    
    def _init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id TEXT PRIMARY KEY,
                title TEXT,
                company TEXT,
                salary TEXT,
                city TEXT,
                experience TEXT,
                education TEXT,
                description TEXT,
                requirements TEXT,
                posted_date TEXT,
                crawled_at TEXT,
                source TEXT,
                url TEXT
            )
        """)
        
        conn.commit()
        conn.close()
    
    def crawl_boss_zhipin(self, keywords: str, city: str = "北京", limit: int = 10, headless: bool = True) -> List[Dict]:
        """
        爬取Boss直聘
        
        Args:
            headless: True=无头模式(Render部署), False=显示浏览器(本地测试)
        """
        print(f"🔍 开始爬取Boss直聘: {keywords} @ {city}")
        
        jobs = []
        
        try:
            with sync_playwright() as p:
                # 根据环境选择浏览器
                # 本地: 可以用 Edge
                # Render: 必须用 Chromium 无头模式
                try:
                    # 尝试使用 Edge (本地开发)
                    if not headless:
                        browser = p.chromium.launch(
                            channel="msedge",  # 使用 Edge
                            headless=False,
                            args=['--disable-blink-features=AutomationControlled']
                        )
                    else:
                        raise Exception("Use Chromium for headless")
                except:
                    # 降级到 Chromium (Render 部署)
                    browser = p.chromium.launch(
                        headless=headless,
                        args=[
                            '--disable-blink-features=AutomationControlled',
                            '--no-sandbox',  # Render 需要
                            '--disable-setuid-sandbox',  # Render 需要
                            '--disable-dev-shm-usage',  # 防止内存不足
                            '--disable-gpu'  # 无头模式不需要GPU
                        ]
                    )
                
                # 创建上下文（设置User-Agent）
                context = browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                
                page = context.new_page()
                
                # 访问搜索页
                city_code = self._get_city_code(city)
                url = f"https://www.zhipin.com/web/geek/job?query={keywords}&city={city_code}"
                
                print(f"📄 访问: {url}")
                page.goto(url, wait_until="networkidle")
                
                # 随机等待（模拟人类）
                time.sleep(random.uniform(2, 4))
                
                # 等待职位列表加载
                try:
                    page.wait_for_selector(".job-card-wrapper", timeout=10000)
                except PlaywrightTimeout:
                    print("⚠️ 页面加载超时，可能需要登录或验证")
                    browser.close()
                    return []
                
                # 滚动页面（加载更多）
                for _ in range(3):
                    page.evaluate("window.scrollBy(0, 1000)")
                    time.sleep(random.uniform(1, 2))
                
                # 获取页面HTML
                html = page.content()
                soup = BeautifulSoup(html, 'html.parser')
                
                # 解析职位卡片
                job_cards = soup.select(".job-card-wrapper")[:limit]
                
                print(f"✅ 找到 {len(job_cards)} 个职位")
                
                for card in job_cards:
                    try:
                        job = self._parse_boss_card(card)
                        if job:
                            jobs.append(job)
                    except Exception as e:
                        print(f"⚠️ 解析职位失败: {e}")
                        continue
                
                browser.close()
                
        except Exception as e:
            print(f"❌ 爬取失败: {e}")
        
        # 保存到数据库
        self._save_jobs(jobs)
        
        return jobs
    
    def _parse_boss_card(self, card) -> Dict:
        """解析Boss直聘职位卡片"""
        try:
            # 职位名称
            title = card.select_one(".job-name").text.strip()
            
            # 公司名称
            company = card.select_one(".company-name").text.strip()
            
            # 薪资
            salary = card.select_one(".salary").text.strip()
            
            # 标签（经验、学历等）
            tags = card.select(".tag-list li")
            experience = tags[0].text.strip() if len(tags) > 0 else "不限"
            education = tags[1].text.strip() if len(tags) > 1 else "不限"
            
            # 职位链接
            link = card.select_one("a.job-card-left")
            url = "https://www.zhipin.com" + link['href'] if link else ""
            
            # 生成唯一ID
            job_id = f"boss_{hash(title + company)}"
            
            return {
                "id": job_id,
                "title": title,
                "company": company,
                "salary": salary,
                "city": "北京",
                "experience": experience,
                "education": education,
                "description": f"{title}职位",
                "requirements": [experience, education],
                "posted_date": datetime.now().strftime("%Y-%m-%d"),
                "source": "Boss直聘",
                "url": url
            }
        except Exception as e:
            print(f"解析卡片失败: {e}")
            return None
    
    def crawl_lagou(self, keywords: str, city: str = "北京", limit: int = 10) -> List[Dict]:
        """
        爬取拉勾网
        
        优点：数据结构清晰
        缺点：需要登录
        """
        print(f"🔍 开始爬取拉勾网: {keywords} @ {city}")
        
        jobs = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=False)
                context = browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                page = context.new_page()
                
                # 拉勾网URL
                url = f"https://www.lagou.com/jobs/list_{keywords}?city={city}"
                page.goto(url, wait_until="networkidle")
                
                time.sleep(random.uniform(3, 5))
                
                # 检查是否需要登录
                if "登录" in page.content():
                    print("⚠️ 需要登录，请手动登录后继续...")
                    input("登录完成后按回车继续...")
                
                # 解析职位
                html = page.content()
                soup = BeautifulSoup(html, 'html.parser')
                
                job_items = soup.select(".con_list_item")[:limit]
                
                for item in job_items:
                    try:
                        job = self._parse_lagou_item(item)
                        if job:
                            jobs.append(job)
                    except Exception as e:
                        print(f"⚠️ 解析失败: {e}")
                
                browser.close()
                
        except Exception as e:
            print(f"❌ 爬取失败: {e}")
        
        self._save_jobs(jobs)
        return jobs
    
    def _parse_lagou_item(self, item) -> Dict:
        """解析拉勾网职位"""
        # 实现类似Boss直聘的解析逻辑
        pass
    
    def _get_city_code(self, city: str) -> str:
        """获取城市代码"""
        city_map = {
            "北京": "101010100",
            "上海": "101020100",
            "深圳": "101280600",
            "杭州": "101210100",
            "广州": "101280100"
        }
        return city_map.get(city, "101010100")
    
    def _save_jobs(self, jobs: List[Dict]):
        """保存职位到数据库"""
        if not jobs:
            return
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for job in jobs:
            cursor.execute("""
                INSERT OR REPLACE INTO jobs 
                (id, title, company, salary, city, experience, education, 
                 description, requirements, posted_date, crawled_at, source, url)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                job['id'],
                job['title'],
                job['company'],
                job['salary'],
                job['city'],
                job['experience'],
                job['education'],
                job['description'],
                json.dumps(job['requirements'], ensure_ascii=False),
                job['posted_date'],
                datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                job['source'],
                job['url']
            ))
        
        conn.commit()
        conn.close()
        
        print(f"💾 已保存 {len(jobs)} 个职位到数据库")
    
    def search_from_db(self, keywords: str, city: str = None, days: int = 7) -> List[Dict]:
        """从数据库搜索职位"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = """
            SELECT * FROM jobs 
            WHERE title LIKE ? 
            AND date(crawled_at) >= date('now', '-' || ? || ' days')
        """
        params = [f"%{keywords}%", days]
        
        if city:
            query += " AND city = ?"
            params.append(city)
        
        query += " ORDER BY crawled_at DESC LIMIT 10"
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        jobs = []
        for row in rows:
            jobs.append({
                "id": row[0],
                "title": row[1],
                "company": row[2],
                "salary": row[3],
                "city": row[4],
                "experience": row[5],
                "education": row[6],
                "description": row[7],
                "requirements": json.loads(row[8]),
                "posted_date": row[9],
                "crawled_at": row[10],
                "source": row[11],
                "url": row[12]
            })
        
        conn.close()
        return jobs


# 使用示例
if __name__ == "__main__":
    crawler = JobCrawler()
    
    # 爬取Boss直聘
    jobs = crawler.crawl_boss_zhipin("Python工程师", "北京", limit=5)
    
    print("\n" + "="*50)
    print(f"爬取完成！共 {len(jobs)} 个职位")
    print("="*50)
    
    for job in jobs:
        print(f"\n📌 {job['title']} @ {job['company']}")
        print(f"   💰 {job['salary']}")
        print(f"   📍 {job['city']} | {job['experience']} | {job['education']}")
        print(f"   🔗 {job['url']}")
    
    # 从数据库搜索
    print("\n" + "="*50)
    print("从数据库搜索...")
    print("="*50)
    
    db_jobs = crawler.search_from_db("Python", "北京", days=7)
    print(f"找到 {len(db_jobs)} 个职位（最近7天）")
