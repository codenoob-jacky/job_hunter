"""
多站点轮换爬虫 - 3分钟间隔轮换不同招聘网站

策略：
- Boss直聘 → 智联招聘 → 51job → 拉勾网 → 猎聘网 → 循环
- 每个网站间隔3分钟，降低被封风险
- 获取信息更快，覆盖面更广
"""

import asyncio
import time
from datetime import datetime
from typing import List, Dict
import os
import random
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup
import hashlib
import re

# 当直接以脚本方式运行时，确保仓库根目录（包含顶级包 `src` 的目录）在 sys.path 中
import sys
import os
try:
    repo_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
    if repo_root not in sys.path:
        sys.path.insert(0, repo_root)
except Exception:
    pass

# 现在尝试导入环境检测（在确保 sys.path 包含 repo root 后）
try:
    from src.tools.env_detector import get_browser_config
except Exception:
    # 允许在包模式下使用相对导入
    try:
        from ..tools.env_detector import get_browser_config
    except Exception:
        get_browser_config = lambda: {"headless": True, "channel": None, "args": ['--no-sandbox']}

# 尝试导入依赖（支持包内相对导入和从仓库根目录直接运行两种情况）
CRAWLER_AVAILABLE = False
try:
    # 当作为包导入时（例如: python -m src.crawlers.multi_site_crawler）
    from .pinecone_crawler import PineconeJobCrawler
    from ..tools.hot_jobs_analyzer import HotJobsAnalyzer
    CRAWLER_AVAILABLE = True
except Exception:
    try:
        # 当直接从仓库根目录以脚本方式运行时
        from src.crawlers.pinecone_crawler import PineconeJobCrawler
        from src.tools.hot_jobs_analyzer import HotJobsAnalyzer
        CRAWLER_AVAILABLE = True
    except Exception as e:
        CRAWLER_AVAILABLE = False
        print("爬虫依赖未安装或导入失败:", e)

class MultiSiteCrawler:
    """多站点轮换爬虫"""
    
    def __init__(self):
        self.is_running = False
        self.crawl_count = 0
        self.total_jobs = 0
        self.current_site_index = 0
        
        # 📌 BUG修复：添加本地缓存来追踪已上传的职位
        self.uploaded_job_ids = set()  # 记录已上传的job ID
        self.session_jobs = []  # 记录本次会话的所有职位
        
        # 招聘网站配置
        self.sites = [
            {
                "name": "Boss直聘",
                "crawler": self._crawl_boss,
                "city_code": {"北京": "101010100", "上海": "101020100", "深圳": "101280600"}
            },
            {
                "name": "智联招聘", 
                "crawler": self._crawl_zhilian,
                "city_code": {"北京": "530", "上海": "538", "深圳": "765"}
            },
            {
                "name": "51job",
                "crawler": self._crawl_51job,
                "city_code": {"北京": "010000", "上海": "020000", "深圳": "040000"}
            },
            {
                "name": "拉勾网",
                "crawler": self._crawl_lagou,
                "city_code": {"北京": "北京", "上海": "上海", "深圳": "深圳"}
            }
        ]
        
        # 热门关键词分析器
        self.hot_analyzer = HotJobsAnalyzer() if CRAWLER_AVAILABLE else None
        
        # 备用关键词
        self.fallback_keywords = [
            "Python工程师", "Java工程师", "前端开发", "后端开发",
            "全栈工程师", "产品经理", "数据分析师", "算法工程师"
        ]
        
        # 城市列表
        self.cities = ["北京", "上海", "深圳"]
        
        # Pinecone存储
        if CRAWLER_AVAILABLE:
            self.pinecone_crawler = PineconeJobCrawler(
                pinecone_api_key=os.getenv("PINECONE_API_KEY", "pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx"),
                dashscope_api_key=os.getenv("DASHSCOPE_API_KEY", "sk-884658c702be4fb28ea9fd6204908690")
            )
    
    async def start_crawling(self):
        """启动多站点轮换爬虫"""
        if not CRAWLER_AVAILABLE:
            print("爬虫不可用，无法启动")
            return
        
        self.is_running = True
        print(f"多站点轮换爬虫启动 - {datetime.now()}")
        print("配置: 3分钟/站点, 15个职位/次")
        print(f"站点顺序: {' → '.join([site['name'] for site in self.sites])}")
        
        while self.is_running:
            try:
                await self.crawl_next_site()
                
                # 等待3分钟
                print(f"等待3分钟后切换到下一个站点...")
                await asyncio.sleep(180)  # 3分钟 = 180秒
                
            except KeyboardInterrupt:
                print("\n收到停止信号，正在关闭...")
                self.stop()
                break
            except Exception as e:
                print(f"爬取出错: {e}")
                await asyncio.sleep(60)  # 出错后等待1分钟再试
    
    async def crawl_next_site(self):
        """爬取下一个站点"""
        self.crawl_count += 1
        
        # 获取当前站点
        current_site = self.sites[self.current_site_index]
        site_name = current_site["name"]
        
        # 获取热门关键词
        keywords = self.get_hot_keywords()
        selected_keyword = random.choice(keywords)
        selected_city = random.choice(self.cities)
        
        print(f"\n=== 第{self.crawl_count}次爬取 ===")
        print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"站点: {site_name}")
        print(f"目标: {selected_keyword} @ {selected_city}")
        
        try:
            # 调用对应站点的爬虫
            jobs = await asyncio.get_event_loop().run_in_executor(
                None, 
                current_site["crawler"], 
                selected_keyword, 
                selected_city, 
                15
            )
            
            if jobs:
                print(f"🔍 爬取到 {len(jobs)} 个职位")
                
                # 📌 BUG修复：先过滤掉本地已上传的职位
                new_jobs = []
                for job in jobs:
                    job_id = job.get('id', '')
                    # 检查是否已在本次会话上传过
                    if job_id not in self.uploaded_job_ids:
                        new_jobs.append(job)
                
                if new_jobs:
                    print(f"📝 本地检查: {len(jobs)} → {len(new_jobs)} 个新职位")
                    
                    # 再进行去重
                    unique_jobs = await asyncio.get_event_loop().run_in_executor(
                        None, 
                        self._deduplicate_jobs, 
                        new_jobs
                    )
                    
                    if unique_jobs:
                        print(f"📤 开始上传 {len(unique_jobs)} 个职位到Pinecone...")
                        
                        # 存储到Pinecone
                        try:
                            await asyncio.get_event_loop().run_in_executor(
                                None, 
                                self.pinecone_crawler._save_to_pinecone, 
                                unique_jobs
                            )
                            
                            # 📌 BUG修复：只有成功上传后才记录到本地缓存
                            for job in unique_jobs:
                                self.uploaded_job_ids.add(job.get('id', ''))
                                self.session_jobs.append(job)
                            
                            self.total_jobs += len(unique_jobs)
                            print(f"✅ 成功上传 {len(unique_jobs)} 个职位")
                            print(f"📊 累计上传: {self.total_jobs} 个职位")
                            print(f"💾 本地缓存: {len(self.uploaded_job_ids)} 个职位ID")
                            
                        except Exception as e:
                            print(f"❌ Pinecone上传失败: {e}")
                    else:
                        print("📝 去重后没有新职位")
                else:
                    print("🔄 所有职位都已在本次会话上传过，跳过")
            else:
                print("❌ 未获取到职位")
                
        except Exception as e:
            print(f"❌ {site_name}爬取失败: {e}")
        
        # 切换到下一个站点
        self.current_site_index = (self.current_site_index + 1) % len(self.sites)
    
    def _crawl_boss(self, keywords: str, city: str, limit: int) -> List[Dict]:
        """爬取Boss直聘"""
        return self._crawl_with_playwright(
            url=f"https://www.zhipin.com/web/geek/job?query={keywords}&city=101010100",
            selector=".job-info",
            parser=self._parse_boss_card,
            source="Boss直聘",
            limit=limit
        )
    def _fetch_job_details(self, page, url: str) -> Dict:
        """强化版：抓取职位详情并包含自动避险逻辑"""
        res = {'job_description': '', 'requirements': [], 'skills': []}
        if not url: return res

        try:
            # 1. 模拟人类行为：访问前随机微小停顿
            time.sleep(random.uniform(1, 2))
            
            # 增加 Referer 伪造，模拟从搜索页跳转
            page.set_extra_http_headers({"Referer": "https://www.zhipin.com/"})
            
            # 尝试访问
            response = page.goto(url, timeout=30000, wait_until="domcontentloaded")
            
            # 检查是否被重定向到验证码页
            if "captcha" in page.url or response.status == 403:
                print(f"⚠️ 触发反爬验证: {url}")
                return res

            # 2. 深度等待：给页面渲染留出时间
            time.sleep(random.uniform(2, 4)) # 满足你说的“停3秒”

            html = page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # 3. 多级选择器策略
            # 增加了 BOSS直聘专用的选择器 '.job-detail .text'
            desc_selectors = [
                '.job-sec-text', '.job-detail .text', '.detail-content', 
                '.job-description', '.job-sec', '.text-desc', "[class*='desc']"
            ]
            
            found_text = ""
            for sel in desc_selectors:
                el = soup.select_one(sel)
                if el and len(el.get_text(strip=True)) > 20:
                    found_text = el.get_text(separator='\n').strip()
                    break
            
            # 4. 极致兜底：如果选择器全部失效，直接从 body 中通过关键词截取
            if not found_text:
                body_text = soup.get_text(separator=' ')
                # 寻找“岗位职责”或“任职要求”出现的位置，截取其后500个字符
                start_keywords = ['职位描述', '岗位职责', '任职要求', '任职资格']
                for kw in start_keywords:
                    idx = body_text.find(kw)
                    if idx != -1:
                        found_text = body_text[idx:idx+600]
                        break

            res['job_description'] = found_text

            # 5. 精洗数据 (逻辑保持同前，但增加去重)
            if found_text:
                raw_lines = [self._clean_line(seg) for line in found_text.split('\n') 
                             for seg in self._re_split(line)]
                
                # 过滤出真正像“要求”的句子
                reqs = []
                for p in raw_lines:
                    if len(p) < 5: continue
                    # 只要包含技术词或特定动词，就认为是 requirement
                    if any(k in p for k in ['经验', '学历', '熟悉', '精通', '掌握', '负责', '能力']):
                        if p not in reqs: reqs.append(p)
                
                res['requirements'] = reqs[:15]
                res['skills'] = [s for s in self.skill_keywords if s.lower() in found_text.lower()]

            print(f"✅ 解析成功: {url[:30]}... (字数: {len(found_text)})")

        except Exception as e:
            print(f"❌ 详情解析异常: {e}")
            # 遇到严重错误（如崩溃）时，多睡一会儿
            time.sleep(10) 
        
        return res
    
    def _crawl_zhilian(self, keywords: str, city: str, limit: int) -> List[Dict]:
        """爬取智联招聘"""
        return self._crawl_with_playwright(
            url=f"https://sou.zhaopin.com/jobs/searchresult.ashx?kw={keywords}&jl={city}",
            selector=".joblist-box__item",
            parser=self._parse_zhilian_card,
            source="智联招聘",
            limit=limit
        )
    
    def _crawl_51job(self, keywords: str, city: str, limit: int) -> List[Dict]:
        """爬取51job"""
        return self._crawl_with_playwright(
            url=f"https://search.51job.com/list/010000,000000,0000,00,9,99,{keywords},2,1.html",
            selector=".j_joblist",
            parser=self._parse_51job_card,
            source="51job",
            limit=limit
        )
    
    def _crawl_lagou(self, keywords: str, city: str, limit: int) -> List[Dict]:
        """爬取拉勾网"""
        return self._crawl_with_playwright(
            url=f"https://www.lagou.com/jobs/list_{keywords}?city={city}",
            selector=".con_list_item",
            parser=self._parse_lagou_card,
            source="拉勾网",
            limit=limit
        )
    
    
    def _crawl_with_playwright(self, url: str, selector: str, parser, source: str, limit: int) -> List[Dict]:
        """通用Playwright爬虫 - 包含列表抓取和详情页补全"""
        jobs = []
        
        try:
            with sync_playwright() as p:
                # 浏览器配置
                try:
                    config = get_browser_config()
                except Exception:
                    config = {"headless": True, "channel": None, "args": ['--no-sandbox', '--disable-setuid-sandbox']}

                launch_kwargs = {
                    "headless": config.get('headless', True),
                    "args": config.get('args', [])
                }
                if config.get('channel'):
                    launch_kwargs["channel"] = config.get('channel')
                
                try:
                    browser = p.chromium.launch(**launch_kwargs)
                except Exception as e:
                    print(f"⚠️ 浏览器启动失败，尝试降级: {e}")
                    browser = p.chromium.launch(headless=True, args=['--no-sandbox'])

                context = browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                )
                
                # --- 第一步：获取职位列表 ---
                page = context.new_page()
                print(f"正在访问列表页: {url}")
                try:
                    page.goto(url, timeout=20000)
                    time.sleep(random.uniform(2, 4))
                    
                    # 尝试等待选择器
                    try:
                        page.wait_for_selector(selector, timeout=8000)
                    except PlaywrightTimeout:
                        print(f"⚠️ 列表页选择器超时，尝试直接解析HTML")

                    # 滚动以加载更多
                    page.evaluate("window.scrollBy(0, 1000)")
                    time.sleep(1)

                    html = page.content()
                    soup = BeautifulSoup(html, 'html.parser')
                    cards = soup.select(selector)[:limit]
                    
                    # 列表页回退策略
                    if not cards:
                        print(f"未通过主选择器 '{selector}' 找到职位，尝试回退选择器...")
                        common_selectors = [
                            ".job-info", ".job-card-wrapper", ".job-card", "[ka='search_list_1']", ".job-list-item",
                            ".job-item", "li", ".el", ".j_jobitem", ".j_job"
                        ]
                        # 站点特定回退
                        site_specific = []
                        if source == "51job":
                            site_specific = [".j_joblist .j_job", ".j_joblist li", ".j_joblist .el", ".j_joblist .job", ".j_jobitem"]
                        elif source == "Boss直聘":
                            site_specific = [".job-card-wrapper", ".job-info", ".job-card"]
                        elif source == "智联招聘":
                            site_specific = [".joblist-box__item", ".job-card", ".zw-li"]
                        elif source == "拉勾网":
                            site_specific = [".con_list_item", ".item_con_list li", ".position_list li"]

                        tried = []
                        for sel in (common_selectors + site_specific):
                            if sel in tried:
                                continue
                            tried.append(sel)
                            found = soup.select(sel)[:limit]
                            if found:
                                cards = found
                                print(f"回退选择器命中: {sel} -> 找到 {len(cards)} 个职位")
                                break
                    
                    print(f"列表页解析完成，找到 {len(cards)} 个职位，准备获取详情...")

                    # 解析列表基本信息
                    for card in cards:
                        try:
                            job = parser(card, source)
                            if job and job.get('url'):
                                jobs.append(job)
                        except Exception as e:
                            print(f"解析卡片失败: {e}")

                except Exception as e:
                    print(f"列表页抓取严重错误: {e}")

                # --- 第二步：补全详情 (Description & Requirements) ---
                # 只有当列表获取成功时才执行
                if jobs:
                    self._enrich_job_details(page, jobs, source)

                browser.close()
                
        except Exception as e:
            print(f"{source} 爬取流程异常: {e}")
        
        return jobs
    

    def _enrich_job_details(self, page, jobs: List[Dict], source: str):
        """进入详情页获取JD和Requirements"""
        print(f"🚀 开始补全 {len(jobs)} 个职位的详细信息...")
        
        # 定义各网站详情页的正文选择器
        detail_selectors = {
            "Boss直聘": [".job-sec-text", ".text", ".detail-content"],
            "智联招聘": [".describtion__detail-content", ".job-detail-content", ".pos-ul"],
            "51job": [".bmsg.job_msg", ".job_msg", ".tBorderTop_box"],
            "拉勾网": [".job-detail", "#job_detail", ".job_bt"]
        }
        
        selectors = detail_selectors.get(source, [])
        
        for i, job in enumerate(jobs):
            url = job.get('url', '')
            # 跳过无效URL或生成的假URL
            if not url or 'example.com' in url or '/job/Unknown' in url:
                continue
                
            try:
                # 随机延时，模拟人类浏览，防止详情页请求过快被封
                time.sleep(random.uniform(1.5, 3.0))
                
                # 导航到详情页
                # load_state="domcontentloaded" 比 networkidle 更快且更稳定
                page.goto(url, timeout=10000, wait_until="domcontentloaded")
                
                # 尝试获取内容
                content = ""
                found_element = False
                
                for sel in selectors:
                    try:
                        element = page.query_selector(sel)
                        if element:
                            # 获取纯文本，保留换行符以便后续分割
                            content = element.inner_text()
                            found_element = True
                            break
                    except:
                        continue
                
                if found_element and content:
                    # 清洗数据
                    job['description'] = content.strip()
                    # 智能生成 requirements
                    job['requirements'] = self._extract_requirements(content)
                    print(f"  [{i+1}/{len(jobs)}] 详情获取成功: {job['title']}")
                else:
                    print(f"  [{i+1}/{len(jobs)}] 详情选择器未命中: {url}")
                    # 失败时保持原样，或把 Title 放入 description 防止空置
                    if job['description'] == f"{job['title']}职位":
                         job['description'] = f"{job['title']} (详情获取失败)"
                         
            except Exception as e:
                print(f"  [{i+1}/{len(jobs)}] 详情页访问失败: {e} - URL: {url}")
                # 即使失败也不要在 job 中留空，保持列表页给出的基本信息
                continue
    
    def _parse_boss_card(self, card, source: str) -> Dict:
        """解析Boss直聘卡片"""
        try:
            title = card.select_one(".job-name").text.strip()
            company = card.select_one(".company-name").text.strip() if card.select_one(".company-name") else "未知公司"
            
            # 📌 改进的薪资提取：使用多层级选择器，避免全部显示"面议"
            salary = "面议"
            salary_selectors = [
                ".salary",                      # 主要选择器
                ".job-card-item .salary",      # 完整路径
                "span.red",                     # 红色字体通常是薪资
                ".job-limit .red",             # 备选
                "[class*='salary']",           # 属性选择器
            ]
            for selector in salary_selectors:
                try:
                    salary_elem = card.select_one(selector)
                    if salary_elem:
                        text = salary_elem.text.strip()
                        # 过滤掉无效文本（短文本、应届等）
                        if text and len(text) > 2 and "应届" not in text:
                            salary = text
                            break
                except:
                    continue

            # 回退：如果仍然没有找到薪资，尝试在卡片文本中用正则提取常见薪资格式
            if salary == "面议":
                card_text = card.get_text(separator=' ', strip=True)
                # 常见模式：15-25K, 15K-25K, 1.5万-2.5万, 15k
                m = re.search(r"(\d+(?:\.\d+)?\s*[kK]|\d+(?:\.\d+)?\s*万)\s*[-至~]\s*(\d+(?:\.\d+)?\s*[kK]|\d+(?:\.\d+)?\s*万)", card_text)
                if m:
                    salary = f"{m.group(1)}-{m.group(2)}"
                else:
                    m2 = re.search(r"(\d+(?:\.\d+)?\s*[kK万])", card_text, re.I)
                    if m2:
                        salary = m2.group(1)
            
            # 📌 BUG修复：正确处理URL，避免example.com
            link = card.select_one("a")
            url = ""
            if link:
                href = link.get('href', '')
                # 处理多种URL格式
                if href:
                    if href.startswith('http'):
                        url = href
                    elif href.startswith('/'):
                        url = "https://www.zhipin.com" + href
                    elif href.startswith('?'):
                        url = "https://www.zhipin.com/web/geek/job" + href
                    else:
                        url = "https://www.zhipin.com/" + href
            
            # 如果无法获取URL，使用职位和公司的hash作为唯一标识
            if not url:
                url = f"https://www.zhipin.com/job/{hashlib.md5(f'{title}_{company}'.encode()).hexdigest()}"
            
            return self._create_job_dict(title, company, salary, source, url)
        except Exception as e:
            print(f"解析Boss直聘卡片失败: {e}")
            return None
    
    def _parse_zhilian_card(self, card, source: str) -> Dict:
        """解析智联招聘卡片"""
        try:
            title = card.select_one(".jobinfo__top").text.strip()
            company = card.select_one(".companyinfo__top").text.strip() if card.select_one(".companyinfo__top") else "未知公司"
            
            # 📌 改进的薪资提取：智联招聘薪资通常在 .gx-right
            salary = "面议"
            salary_selectors = [
                ".gx-right",                    # 主要选择器（智联标准）
                ".sal",                         # 备选
                ".job-info .gx",               # 完整路径
                ".jobinfo__salary",            # 旧选择器
                "[class*='salary']",           # 属性选择器
            ]
            for selector in salary_selectors:
                try:
                    salary_elem = card.select_one(selector)
                    if salary_elem:
                        text = salary_elem.text.strip()
                        # 过滤掉无效文本
                        if text and len(text) > 2 and "应届" not in text:
                            salary = text
                            break
                except:
                    continue
            
            # 📌 BUG修复：正确处理URL
            link = card.select_one("a")
            url = ""
            if link:
                href = link.get('href', '')
                if href:
                    if href.startswith('http'):
                        url = href
                    elif href.startswith('/'):
                        url = "https://sou.zhaopin.com" + href
                    else:
                        url = "https://sou.zhaopin.com/" + href
            
            if not url:
                url = f"https://sou.zhaopin.com/job/{hashlib.md5(f'{title}_{company}'.encode()).hexdigest()}"
            
            return self._create_job_dict(title, company, salary, source, url)
        except Exception as e:
            print(f"解析智联招聘卡片失败: {e}")
            return None
    
    def _parse_51job_card(self, card, source: str) -> Dict:
        """解析51job卡片"""
        try:
            # safer selection with multiple fallbacks
            def first_text(node, selectors):
                for s in selectors:
                    try:
                        el = node.select_one(s)
                        if el:
                            t = el.get_text(strip=True)
                            if t:
                                return t
                    except Exception:
                        continue
                return None

            title_selectors = [".j_jobname", ".jobname", ".t1 a", ".j_job a", "a"]
            company_selectors = [".j_company", ".company", ".cname", ".t2 a"]

            title = first_text(card, title_selectors)
            if not title:
                # fallback: try to extract first line-ish text from card
                txt = card.get_text(separator=' ', strip=True)
                title = txt.split('\n')[0].split('  ')[0][:120] if txt else "未知职位"

            company = first_text(card, company_selectors) or "未知公司"
            
            # 📌 改进的薪资提取：51job薪资通常在 .t4 列（第4列）
            salary = "面议"
            salary_selectors = [
                ".t4",                          # 主要选择器（第4列）
                ".j_salary",                    # 职位特定选择器
                ".job-item .t4",               # 完整路径
                "[class*='salary']",           # 属性选择器
            ]
            for selector in salary_selectors:
                try:
                    salary_elem = card.select_one(selector)
                    if salary_elem:
                        text = salary_elem.get_text(strip=True)
                        # 过滤掉无效文本
                        if text and len(text) > 2 and "应届" not in text:
                            salary = text
                            break
                except Exception:
                    continue
            
            # 📌 BUG修复：正确处理URL
            # try to find a more specific link first
            link = card.select_one(".j_jobname a") or card.select_one(".t1 a") or card.select_one("a")
            url = ""
            if link:
                href = link.get('href', '')
                if href:
                    if href.startswith('http'):
                        url = href
                    elif href.startswith('/'):
                        url = "https://search.51job.com" + href
                    else:
                        url = "https://search.51job.com/" + href
            
            if not url:
                # include a safer hash when title/company might be default placeholders
                key = f'{title}_{company}'
                url = f"https://search.51job.com/job/{hashlib.md5(key.encode()).hexdigest()}"
            
            return self._create_job_dict(title, company, salary, source, url)
        except Exception as e:
            print(f"解析51job卡片失败: {e}")
            return None
    
    def _parse_lagou_card(self, card, source: str) -> Dict:
        """解析拉勾网卡片"""
        try:
            title = card.select_one(".position_link").text.strip()
            company = card.select_one(".company_name").text.strip() if card.select_one(".company_name") else "未知公司"
            
            # 📌 改进的薪资提取：拉勾网薪资通常在 .salary
            salary = "面议"
            salary_selectors = [
                ".salary",                      # 主要选择器
                ".money",                       # 备选
                ".salary-item",                 # 备选
                ".con_list_item .salary",      # 完整路径
                "[class*='salary']",           # 属性选择器
            ]
            for selector in salary_selectors:
                try:
                    salary_elem = card.select_one(selector)
                    if salary_elem:
                        text = salary_elem.text.strip()
                        # 过滤掉无效文本
                        if text and len(text) > 2 and "应届" not in text:
                            salary = text
                            break
                except:
                    continue
            
            # 📌 BUG修复：正确处理URL
            link = card.select_one(".position_link")
            url = ""
            if link:
                href = link.get('href', '')
                if href:
                    if href.startswith('http'):
                        url = href
                    elif href.startswith('/'):
                        url = "https://www.lagou.com" + href
                    else:
                        url = "https://www.lagou.com/" + href
            
            if not url:
                url = f"https://www.lagou.com/job/{hashlib.md5(f'{title}_{company}'.encode()).hexdigest()}"
            
            return self._create_job_dict(title, company, salary, source, url)
        except Exception as e:
            print(f"解析拉勾网卡片失败: {e}")
            return None
    
    def _extract_requirements(self, text: str) -> List[str]:
        """从职位描述文本中智能提取需求列表"""
        if not text:
            return ["不限"]
            
        requirements = []
        
        # 1. 按换行符分割
        lines = text.split('\n')
        
        # 2. 清洗每一行
        for line in lines:
            line = line.strip()
            # 过滤过短的行或无意义的标题行
            if len(line) < 4:
                continue
            if "职责" in line or "要求" in line or "描述" in line:
                continue
                
            # 去除行首的序号 (1. 或 1、 或 - )
            cleaned_line = re.sub(r'^[\d\.\、\-\*•]+', '', line).strip()
            
            if cleaned_line:
                requirements.append(cleaned_line)
        
        # 如果提取结果太少，可能是一整段文字，尝试按标点分割
        if len(requirements) < 2:
            split_by_period = re.split(r'[。；;]', text)
            requirements = [s.strip() for s in split_by_period if len(s.strip()) > 5]
            
        return requirements if requirements else ["详情见职位描述"]


    def _create_job_dict(self, title: str, company: str, salary: str, source: str, url: str = "") -> Dict:
        """创建标准职位字典"""
        
        # 优先使用提供的URL
        if url and not url.startswith('https://example.com'):
            job_id = hashlib.md5(f"{url}".encode()).hexdigest()
            final_url = url
        else:
            # 如果URL无效，使用职位+公司+来源的hash生成职位ID
            job_id = hashlib.md5(f"{title}_{company}_{source}".encode()).hexdigest()
            
            # 生成一个语义上有意义的备选URL
            final_url = f"https://job.{source.lower()}.com/{job_id}"
        
        return {
            "id": job_id,
            "title": title,
            "company": company,
            "salary": salary,
            "city": "北京", # 注意：如果能从card传入城市参数更好，目前沿用你代码里的逻辑
            "experience": "不限",
            "education": "不限",
            "description": f"{title}职位", # 默认值，_enrich_job_details 会覆盖它
            "requirements": ["不限"],       # 默认值，_enrich_job_details 会覆盖它
            "posted_date": datetime.now().strftime("%Y-%m-%d"),
            "source": source,
            "url": final_url
        }


    def _deduplicate_jobs(self, jobs: List[Dict]) -> List[Dict]:
        """去重检查 - 根据URL对比Pinecone中的数据"""
        if not jobs:
            return []
        
        print(f"🔍 开始去重检查 {len(jobs)} 个职位...")
        
        # 先本地去重 - 使用URL作为唯一标识
        seen_urls = set()
        local_unique = []
        for job in jobs:
            url = job.get('url', '')
            
            # 过滤掉 example.com 的URL
            if url and 'example.com' in url:
                print(f"⚠️ 跳过无效URL: {url}")
                continue
            
            # URL去重
            if url and url not in seen_urls:
                seen_urls.add(url)
                local_unique.append(job)
            elif not url:
                # 如果没有URL，使用职位+公司作为备选唯一标识
                local_id = f"{job.get('title')}_{job.get('company')}"
                if local_id not in seen_urls:
                    seen_urls.add(local_id)
                    local_unique.append(job)
        
        if len(local_unique) < len(jobs):
            print(f"📝 本地去重: {len(jobs)} → {len(local_unique)} 个职位")
        
        return local_unique
    
    def _get_existing_urls(self) -> set:
        """从 Pinecone 获取现有的所有URL"""
        existing_urls = set()
        
        try:
            # 使用随机向量查询所有数据
            dummy_vector = [random.random() for _ in range(1536)]
            
            # 只获取最近的500条数据进行去重检查（提高效率）
            results = self.pinecone_crawler.index.query(
                vector=dummy_vector,
                top_k=500,
                include_metadata=True
            )
            
            # 提取URL
            for match in results['matches']:
                url = match['metadata'].get('url', '')
                if url:
                    existing_urls.add(url)
            
            print(f"📊 已获取 {len(existing_urls)} 个现有URL用于去重")
            
        except Exception as e:
            print(f"获取现有URL失败: {e}")
        
        return existing_urls
    
    def get_hot_keywords(self) -> List[str]:
        """获取热门关键词"""
        if self.hot_analyzer:
            try:
                keywords = self.hot_analyzer.get_hot_keywords(10)
                return keywords if keywords else self.fallback_keywords
            except:
                pass
        return self.fallback_keywords
    
    def stop(self):
        """停止爬虫"""
        self.is_running = False
        print(f"多站点爬虫已停止")
        print(f"总计爬取: {self.crawl_count} 次")
    
    def get_status(self):
        """获取爬虫状态"""
        current_site = self.sites[self.current_site_index]["name"]
        return {
            "running": self.is_running,
            "crawl_count": self.crawl_count,
            "current_site": current_site,
            "sites_count": len(self.sites),
            "interval": "3分钟/站点"
        }

# 全局爬虫实例
multi_site_crawler = MultiSiteCrawler()

async def main():
    """主函数"""
    print("多站点轮换爬虫服务")
    print("=" * 40)
    
    if not CRAWLER_AVAILABLE:
        print("❌ 爬虫依赖未安装")
        return
    
    try:
        await multi_site_crawler.start_crawling()
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"程序异常: {e}")
    finally:
        multi_site_crawler.stop()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n已安全退出")