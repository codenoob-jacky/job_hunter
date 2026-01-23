# 🚀 免费爬虫方案 - 快速开始

## 📦 安装依赖

```bash
# 1. 安装Python包
pip install playwright beautifulsoup4 apscheduler

# 2. 安装浏览器（重要！）
playwright install chromium
```

## 🎯 使用方法

### 方式1：直接运行爬虫（测试）

```bash
python real_crawler.py
```

**会发生什么：**
1. 打开Chrome浏览器
2. 访问Boss直聘
3. 搜索"Python工程师"
4. 提取职位信息
5. 保存到 `jobs.db`

### 方式2：集成到Multi-Agent

```bash
python job_hunter_crew.py
```

**流程：**
```
用户输入简历
    ↓
简历分析 Agent
    ↓
爬虫实时获取职位 ← 这里！
    ↓
职位匹配 Agent（使用真实数据）
    ↓
简历优化 Agent
    ↓
面试准备 Agent
```

---

## 🔧 工作原理

### 1. Playwright 模拟真人浏览

```python
# 启动真实浏览器
browser = p.chromium.launch(headless=False)

# 设置User-Agent（伪装）
context = browser.new_context(
    user_agent='Mozilla/5.0 ...'
)

# 访问网站
page.goto("https://www.zhipin.com/...")

# 等待加载
page.wait_for_selector(".job-card-wrapper")

# 提取数据
html = page.content()
```

### 2. BeautifulSoup 解析HTML

```python
soup = BeautifulSoup(html, 'html.parser')

# 找到所有职位卡片
job_cards = soup.select(".job-card-wrapper")

# 提取信息
for card in job_cards:
    title = card.select_one(".job-name").text
    company = card.select_one(".company-name").text
    salary = card.select_one(".salary").text
```

### 3. SQLite 本地存储

```python
# 保存到数据库
cursor.execute("""
    INSERT INTO jobs (title, company, salary, ...)
    VALUES (?, ?, ?, ...)
""", (title, company, salary, ...))
```

### 4. 智能缓存策略

```
第一次搜索 → 爬虫获取 → 存数据库
第二次搜索 → 先查数据库（7天内）
数据过期 → 重新爬取
```

---

## ⚠️ 常见问题

### Q1: 浏览器一闪而过？
**A:** 改为非无头模式，可以看到过程
```python
browser = p.chromium.launch(headless=False)  # 显示浏览器
```

### Q2: 提示需要登录？
**A:** Boss直聘有时需要登录
```python
# 方案1: 手动登录
input("请手动登录后按回车...")

# 方案2: 保存Cookie（下次自动登录）
context = browser.new_context(storage_state="auth.json")
```

### Q3: 被识别为机器人？
**A:** 增加随机延迟
```python
import random
time.sleep(random.uniform(2, 5))  # 随机等待2-5秒
```

### Q4: 爬取速度慢？
**A:** 并发爬取多个网站
```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=3) as executor:
    boss_jobs = executor.submit(crawl_boss, keywords)
    lagou_jobs = executor.submit(crawl_lagou, keywords)
```

---

## 🎨 进阶优化

### 1. 定时自动更新

```python
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()

# 每小时更新一次
scheduler.add_job(
    crawler.crawl_boss_zhipin,
    'interval',
    hours=1,
    args=["Python工程师", "北京", 20]
)

scheduler.start()
```

### 2. 多网站聚合

```python
def crawl_all_sources(keywords):
    jobs = []
    jobs += crawler.crawl_boss_zhipin(keywords)
    jobs += crawler.crawl_lagou(keywords)
    jobs += crawler.crawl_liepin(keywords)
    return jobs
```

### 3. 代理IP池（防封）

```python
proxies = [
    "http://proxy1.com:8080",
    "http://proxy2.com:8080",
]

context = browser.new_context(
    proxy={"server": random.choice(proxies)}
)
```

---

## 📊 数据质量对比

| 数据源 | 新鲜度 | 准确性 | 完整性 |
|--------|--------|--------|--------|
| **模拟数据** | ❌ | ⭐⭐ | ⭐⭐⭐ |
| **爬虫数据** | ✅ 实时 | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ |
| **官方API** | ✅ 实时 | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |

---

## 🚦 使用建议

### 开发阶段
```python
# 使用模拟数据（快速测试）
CRAWLER_AVAILABLE = False
```

### 测试阶段
```python
# 使用爬虫（小规模）
crawler.crawl_boss_zhipin(keywords, limit=5)
```

### 生产阶段
```python
# 定时爬取 + 数据库缓存
scheduler.add_job(crawl_all, 'interval', hours=1)
```

---

## 📝 法律提示

✅ **合法使用**：
- 个人学习研究
- 小规模测试
- 遵守robots.txt
- 控制请求频率

❌ **禁止行为**：
- 商业化销售数据
- 高频爬取（DDoS）
- 绕过付费墙
- 侵犯版权

---

## 🎯 下一步

1. **运行测试**: `python real_crawler.py`
2. **查看数据**: 打开 `jobs.db`（用SQLite工具）
3. **集成系统**: `python job_hunter_crew.py`
4. **部署上线**: 添加定时任务

有问题随时问！🚀
