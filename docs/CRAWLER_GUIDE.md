# 真实爬虫实现指南

## 方案对比

| 方案 | 优点 | 缺点 | 推荐度 |
|------|------|------|--------|
| **官方API** | 稳定、合法 | 需要申请、有限额 | ⭐⭐⭐⭐⭐ |
| **爬虫** | 数据全、免费 | 反爬、不稳定 | ⭐⭐⭐ |
| **第三方聚合** | 开箱即用 | 收费、数据延迟 | ⭐⭐⭐⭐ |
| **自建数据库** | 可控、快速 | 需要维护 | ⭐⭐⭐⭐ |

---

## 1. 官方API（推荐）

### Boss直聘开放平台
```python
# 需要申请企业账号
# https://open.zhipin.com/

import requests

def search_boss_api(keywords, city):
    response = requests.post(
        "https://open.zhipin.com/api/jobs/search",
        headers={"Authorization": "Bearer YOUR_TOKEN"},
        json={"keywords": keywords, "city": city}
    )
    return response.json()
```

### 拉勾网API
```python
# https://www.lagou.com/lgeduljapi/

def search_lagou_api(keywords, city):
    response = requests.get(
        "https://www.lagou.com/jobs/positionAjax.json",
        params={"city": city, "kd": keywords}
    )
    return response.json()
```

---

## 2. 爬虫实现（需处理反爬）

### 使用 Playwright（推荐）
```bash
pip install playwright
playwright install
```

```python
from playwright.sync_api import sync_playwright
import json

def crawl_boss_zhipin(keywords, city="北京"):
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        
        # 访问搜索页
        url = f"https://www.zhipin.com/web/geek/job?query={keywords}&city={city}"
        page.goto(url)
        
        # 等待加载
        page.wait_for_selector(".job-card-wrapper")
        
        # 提取职位
        jobs = page.eval_on_selector_all(".job-card-wrapper", """
            elements => elements.map(el => ({
                title: el.querySelector('.job-name').textContent,
                company: el.querySelector('.company-name').textContent,
                salary: el.querySelector('.salary').textContent,
                experience: el.querySelector('.tag-list').textContent
            }))
        """)
        
        browser.close()
        return jobs

# 使用
jobs = crawl_boss_zhipin("Python工程师")
print(json.dumps(jobs, ensure_ascii=False, indent=2))
```

---

## 3. 第三方聚合API

### 天眼查招聘API
```python
# https://open.tianyancha.com/

def search_tianyancha(keywords):
    response = requests.get(
        "https://open.tianyancha.com/services/open/hr/2.0",
        headers={"Authorization": "YOUR_TOKEN"},
        params={"keyword": keywords}
    )
    return response.json()
```

### RapidAPI 招聘聚合
```python
# https://rapidapi.com/

import requests

def search_rapidapi(keywords):
    response = requests.get(
        "https://job-search-api.p.rapidapi.com/search",
        headers={
            "X-RapidAPI-Key": "YOUR_KEY",
            "X-RapidAPI-Host": "job-search-api.p.rapidapi.com"
        },
        params={"query": keywords}
    )
    return response.json()
```

---

## 4. 自建爬虫服务（推荐架构）

### 架构设计
```
定时任务 (APScheduler)
    ↓
爬虫 (Playwright/Scrapy)
    ↓
数据清洗
    ↓
存储 (PostgreSQL + Redis)
    ↓
API服务 (FastAPI)
    ↓
Multi-Agent 调用
```

### 实现示例
```python
# crawler_service.py
from apscheduler.schedulers.background import BackgroundScheduler
from sqlalchemy import create_engine
import redis

class JobCrawlerService:
    def __init__(self):
        self.db = create_engine("postgresql://localhost/jobs")
        self.cache = redis.Redis()
        self.scheduler = BackgroundScheduler()
        
    def start(self):
        # 每小时更新一次
        self.scheduler.add_job(
            self.crawl_all_sources,
            'interval',
            hours=1
        )
        self.scheduler.start()
    
    def crawl_all_sources(self):
        # 爬取多个来源
        jobs = []
        jobs += self.crawl_boss()
        jobs += self.crawl_lagou()
        jobs += self.crawl_liepin()
        
        # 去重、清洗
        jobs = self.deduplicate(jobs)
        
        # 存储
        self.save_to_db(jobs)
        self.cache_hot_jobs(jobs)
    
    def search(self, keywords, city):
        # 先查缓存
        cached = self.cache.get(f"jobs:{keywords}:{city}")
        if cached:
            return json.loads(cached)
        
        # 查数据库
        return self.query_db(keywords, city)
```

---

## 5. 最简单方案：RSS订阅

很多招聘网站提供RSS：
```python
import feedparser

def get_jobs_from_rss():
    feed = feedparser.parse("https://www.example.com/jobs.rss")
    return [entry.title for entry in feed.entries]
```

---

## 推荐实施步骤

### 阶段1：快速验证（1天）
- 使用模拟数据 + 时间戳
- 验证 Multi-Agent 流程

### 阶段2：接入真实数据（3天）
- 选择1-2个招聘网站
- 实现简单爬虫
- 存储到 SQLite

### 阶段3：生产优化（1周）
- 定时更新
- 反爬处理
- 数据清洗
- 缓存优化

### 阶段4：商业化（可选）
- 申请官方API
- 付费聚合服务
- 自建爬虫集群

---

## 法律风险提示

⚠️ **爬虫注意事项**：
1. 遵守 robots.txt
2. 控制请求频率
3. 不要商业化使用
4. 优先使用官方API

✅ **合法方案**：
1. 官方API
2. 公开RSS
3. 用户主动提供
4. 合作数据源
