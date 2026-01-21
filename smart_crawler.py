"""
智能爬虫 - 自动适配本地和云端环境

特性：
- 本地开发：使用 Edge，显示浏览器
- Render部署：使用 Chromium 无头模式
- 自动降级：Edge失败 → Chromium
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict
import time
import random
import hashlib
from env_detector import get_browser_config, is_production

class SmartCrawler:
    """智能爬虫 - 自动适配环境"""
    
    def crawl_boss_zhipin(self, keywords: str, city: str = "北京", limit: int = 10) -> List[Dict]:
        """爬取Boss直聘"""
        print(f"开始爬取: {keywords} @ {city}")
        
        # 获取浏览器配置
        config = get_browser_config()
        print(f"浏览器: {config['channel'] or 'Chromium'} (无头={config['headless']})")
        
        jobs = []
        
        try:
            with sync_playwright() as p:
                # 启动浏览器
                try:
                    if config['channel']:
                        # 尝试使用指定浏览器（如 Edge）
                        browser = p.chromium.launch(
                            channel=config['channel'],
                            headless=config['headless'],
                            args=config['args']
                        )
                    else:
                        # 使用默认 Chromium
                        browser = p.chromium.launch(
                            headless=config['headless'],
                            args=config['args']
                        )
                except Exception as e:
                    print(f"⚠️ 浏览器启动失败，尝试降级: {e}")
                    # 降级到 Chromium 无头模式
                    browser = p.chromium.launch(
                        headless=True,
                        args=['--no-sandbox', '--disable-setuid-sandbox']
                    )
                
                context = browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                page = context.new_page()
                
                # 访问页面
                city_code = self._get_city_code(city)
                url = f"https://www.zhipin.com/web/geek/job?query={keywords}&city={city_code}"
                
                print(f"访问: {url}")
                # 先访问首页，再跳转到搜索页
                try:
                    page.goto("https://www.zhipin.com", timeout=15000)
                    time.sleep(2)
                    page.goto(url, timeout=15000)
                except Exception as e:
                    print(f"网络超时，尝试直接访问: {e}")
                    page.goto(url, wait_until="domcontentloaded", timeout=20000)
                
                # 等待加载
                time.sleep(random.uniform(2, 4))
                
                # 尝试多个可能的选择器
                selectors = [".job-info", ".job-card-wrapper", ".job-card", "[ka='search_list_1']", ".job-list-item"]
                found_selector = None
                
                for selector in selectors:
                    try:
                        page.wait_for_selector(selector, timeout=5000)
                        found_selector = selector
                        print(f"找到选择器: {selector}")
                        break
                    except PlaywrightTimeout:
                        continue
                
                if not found_selector:
                    print("所有选择器都超时，尝试直接解析页面")
                    # 不等待，直接解析当前页面
                    time.sleep(5)  # 给页面更多时间加载
                
                # 滚动加载
                for _ in range(3):
                    page.evaluate("window.scrollBy(0, 1000)")
                    time.sleep(random.uniform(1, 2))
                
                # 解析页面
                html = page.content()
                soup = BeautifulSoup(html, 'html.parser')
                
                # 尝试多个选择器找职位卡片
                job_cards = []
                for selector in [".job-info", ".job-card-wrapper", ".job-card", "[ka='search_list_1']", ".job-list-item"]:
                    job_cards = soup.select(selector)[:limit]
                    if job_cards:
                        print(f"使用选择器 {selector} 找到 {len(job_cards)} 个职位")
                        break
                
                # 如果还是没找到，打印页面信息调试
                if not job_cards:
                    print("未找到职位卡片，打印页面信息:")
                    print(f"页面标题: {soup.title.text if soup.title else 'None'}")
                    print(f"页面长度: {len(html)} 字符")
                    # 查找包含"工程师"的元素
                    engineer_elements = soup.find_all(string=lambda text: text and "工程师" in text)
                    print(f"包含'工程师'的元素: {len(engineer_elements)} 个")
                    if engineer_elements:
                        for i, elem in enumerate(engineer_elements[:3]):
                            print(f"  {i+1}. {elem.strip()[:50]}...")
                
                print(f"找到 {len(job_cards)} 个职位")
                
                for card in job_cards:
                    try:
                        job = self._parse_card(card)
                        if job:
                            jobs.append(job)
                    except Exception as e:
                        print(f"解析失败: {e}")
                
                browser.close()
                
        except Exception as e:
            print(f"爬取失败: {e}")
        
        return jobs
    
    def get_job_details(self, job_url: str) -> Dict:
        """获取职位详情页信息"""
        if not job_url or job_url == "":
            return {}
        
        try:
            with sync_playwright() as p:
                config = get_browser_config()
                
                try:
                    if config['channel']:
                        browser = p.chromium.launch(
                            channel=config['channel'],
                            headless=config['headless'],
                            args=config['args']
                        )
                    else:
                        browser = p.chromium.launch(
                            headless=config['headless'],
                            args=config['args']
                        )
                except Exception:
                    browser = p.chromium.launch(
                        headless=True,
                        args=['--no-sandbox', '--disable-setuid-sandbox']
                    )
                
                context = browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                page = context.new_page()
                
                print(f"获取详情: {job_url}")
                page.goto(job_url, timeout=15000)
                time.sleep(random.uniform(2, 4))
                
                html = page.content()
                soup = BeautifulSoup(html, 'html.parser')
                
                # 解析职位详情
                details = self._parse_job_details(soup)
                
                browser.close()
                return details
                
        except Exception as e:
            print(f"获取详情失败: {e}")
            return {}
    
    def _parse_job_details(self, soup) -> Dict:
        """解析职位详情页"""
        details = {
            "job_description": "",
            "requirements": [],
            "responsibilities": [],
            "skills": [],
            "benefits": []
        }
        
        try:
            # 职位描述 - 多种可能的选择器
            desc_selectors = [
                ".job-sec-text",
                ".job-detail-text", 
                ".text-desc",
                ".job-description",
                "[class*='desc']"
            ]
            
            for selector in desc_selectors:
                desc_elem = soup.select_one(selector)
                if desc_elem:
                    details["job_description"] = desc_elem.get_text().strip()
                    break
            
            # 如果没找到主要描述，尝试获取所有文本内容
            if not details["job_description"]:
                # 查找包含关键词的段落
                all_text = soup.get_text()
                if "职位要求" in all_text or "任职要求" in all_text:
                    # 提取相关段落
                    paragraphs = soup.find_all(['p', 'div'], string=lambda text: text and any(keyword in text for keyword in ["要求", "职责", "技能"]))
                    if paragraphs:
                        details["job_description"] = "\n".join([p.get_text().strip() for p in paragraphs[:3]])
            
            # 解析要求和技能
            desc_text = details["job_description"]
            if desc_text:
                # 提取技能关键词
                skill_keywords = [
                    "Python", "Java", "JavaScript", "React", "Vue", "Node.js",
                    "MySQL", "Redis", "MongoDB", "Docker", "Kubernetes", "AWS",
                    "Git", "Linux", "Spring", "Django", "Flask", "FastAPI"
                ]
                
                found_skills = []
                for skill in skill_keywords:
                    if skill.lower() in desc_text.lower():
                        found_skills.append(skill)
                
                details["skills"] = found_skills
                
                # 提取要求列表
                lines = desc_text.split('\n')
                requirements = []
                for line in lines:
                    line = line.strip()
                    if line and ("要求" in line or "经验" in line or "学历" in line):
                        requirements.append(line)
                
                details["requirements"] = requirements[:5]  # 只取前5个
            
        except Exception as e:
            print(f"解析详情失败: {e}")
        
        return details
    
    def crawl_with_details(self, keywords: str, city: str = "北京", limit: int = 5) -> List[Dict]:
        """爬取职位列表并获取详情"""
        print(f"开始爬取带详情的职位: {keywords} @ {city}")
        
        # 先获取职位列表
        jobs = self.crawl_boss_zhipin(keywords, city, limit)
        
        # 为每个职位获取详情
        for i, job in enumerate(jobs):
            print(f"获取详情 {i+1}/{len(jobs)}: {job['title']}")
            
            if job.get('detail_url'):
                details = self.get_job_details(job['detail_url'])
                
                # 合并详情信息
                job.update({
                    "full_description": details.get("job_description", ""),
                    "detailed_requirements": details.get("requirements", []),
                    "required_skills": details.get("skills", []),
                    "responsibilities": details.get("responsibilities", []),
                    "benefits": details.get("benefits", [])
                })
                
                # 更新描述和要求
                if details.get("job_description"):
                    job["description"] = details["job_description"][:200] + "..."
                if details.get("requirements"):
                    job["requirements"] = details["requirements"]
                if details.get("skills"):
                    job["skills"] = details["skills"]
            
            # 防止请求过频
            time.sleep(random.uniform(1, 3))
        
        return jobs
    
    def _parse_card(self, card) -> Dict:
        """解析职位卡片 - 支持Boss直聘新版页面结构"""
        try:
            # 职位名称
            title_elem = card.select_one(".job-name")
            if not title_elem:
                return None
            title = title_elem.text.strip()
            
            # 公司名称 - 在整个页面中查找相关元素
            company = "未知公司"
            
            # 方法1: 在父容器中查找
            parent = card.find_parent()
            while parent and company == "未知公司":
                company_elem = parent.select_one(".company-name")
                if company_elem:
                    company = company_elem.text.strip()
                    break
                parent = parent.find_parent()
            
            # 方法2: 在同级元素中查找
            if company == "未知公司":
                siblings = card.find_parent().find_all() if card.find_parent() else []
                for sibling in siblings:
                    if 'company' in str(sibling.get('class', [])).lower():
                        company = sibling.text.strip()
                        break
            
            # 薪资 - 多种方式查找
            salary = "面议"
            salary_selectors = [".salary", ".red", ".money", ".job-limit"]
            
            for selector in salary_selectors:
                salary_elem = card.select_one(selector)
                if salary_elem and 'k' in salary_elem.text.lower():
                    salary = salary_elem.text.strip()
                    break
            
            # 如果在job-info内部没找到，在父容器中查找
            if salary == "面议":
                parent = card.find_parent()
                if parent:
                    for selector in salary_selectors:
                        salary_elem = parent.select_one(selector)
                        if salary_elem and 'k' in salary_elem.text.lower():
                            salary = salary_elem.text.strip()
                            break
            
            # 获取链接
            link = title_elem.get('href') if title_elem.name == 'a' else None
            url = "https://www.zhipin.com" + link if link else ""
            
            # 生成唯一ID
            job_id = hashlib.md5(f"{title}{company}".encode()).hexdigest()
            
            print(f"解析结果: {title} @ {company} - {salary}")
            
            return {
                "id": job_id,
                "title": title,
                "company": company,
                "salary": salary,
                "city": "北京",
                "experience": "不限",
                "education": "不限",
                "description": f"{title}职位",
                "requirements": ["不限"],
                "posted_date": datetime.now().strftime("%Y-%m-%d"),
                "source": "Boss直聘",
                "url": url,
                "detail_url": url  # 保存详情链接用于后续获取
            }
        except Exception as e:
            print(f"解析失败: {e}")
            return None
    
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


# 测试
if __name__ == "__main__":
    from env_detector import print_environment_info
    
    print_environment_info()
    
    crawler = SmartCrawler()
    jobs = crawler.crawl_boss_zhipin("Python工程师", "北京", 3)
    
    print(f"\n找到 {len(jobs)} 个职位:")
    for job in jobs:
        print(f"  {job['title']} @ {job['company']} - {job['salary']}")
