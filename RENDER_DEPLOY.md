# Render 部署配置

## 📦 安装 Playwright 浏览器

在 Render 上需要特殊配置才能运行 Playwright。

### 方案1: 使用 Buildpack（推荐）

在 Render Dashboard 设置：

**Environment Variables:**
```
PLAYWRIGHT_BROWSERS_PATH=/opt/render/project/.cache/ms-playwright
PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=0
```

**Build Command:**
```bash
pip install -r requirements.txt && playwright install --with-deps chromium
```

**Start Command:**
```bash
uvicorn app:app --host 0.0.0.0 --port $PORT
```

---

### 方案2: 使用 Docker（最稳定）

创建 `Dockerfile`:

```dockerfile
FROM mcr.microsoft.com/playwright/python:v1.40.0-jammy

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码
COPY . .

# 暴露端口
EXPOSE 8000

# 启动服务
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

在 Render 选择 "Docker" 部署类型。

---

### 方案3: 不用爬虫（最简单）

如果 Render 配置太复杂，可以：

1. **本地爬取** → 定时运行爬虫
2. **上传到 Pinecone** → 云端存储
3. **Render 只做 API** → 从 Pinecone 读取

```python
# 本地运行（每小时一次）
python pinecone_crawler.py

# Render 只提供 API
# 从 Pinecone 读取数据，不需要浏览器
```

---

## 🚀 推荐架构

### 架构1: 分离式（推荐）

```
本地/定时任务服务器
    ↓
爬虫 (Playwright)
    ↓
Pinecone (云端存储)
    ↑
Render (API服务)
    ↓
用户
```

**优势:**
- Render 不需要浏览器
- 爬虫可以在本地/其他服务器运行
- 部署简单

### 架构2: 一体式

```
Render (Docker)
    ├─ Playwright 爬虫
    ├─ FastAPI 服务
    └─ Pinecone 存储
```

**优势:**
- 完全自动化
- 无需额外服务器

**缺点:**
- 配置复杂
- 资源消耗大

---

## 📝 具体步骤

### 使用方案3（最简单）

#### 1. 本地运行爬虫

```bash
# 本地 Windows (使用 Edge)
python pinecone_crawler.py
```

#### 2. 修改 Render 代码

```python
# app.py - 只保留 API，不运行爬虫

from job_search_tool_v2 import JobSearchTool

# 只从 Pinecone 读取，不爬取
tool = JobSearchTool(
    pinecone_api_key=os.getenv("PINECONE_API_KEY"),
    dashscope_api_key=os.getenv("DASHSCOPE_API_KEY")
)

@app.post("/api/job/analyze")
async def analyze_job_hunt(request: JobHuntRequest):
    # 直接从 Pinecone 搜索，不触发爬虫
    result = job_hunter.analyze_and_match(...)
    return result
```

#### 3. 部署到 Render

```bash
# requirements.txt 不需要 playwright
crewai>=0.28.0
langchain>=0.1.0
fastapi>=0.109.0
pinecone-client>=3.0.0
dashscope>=1.14.0
# 移除: playwright, beautifulsoup4
```

#### 4. 定时更新（可选）

使用 GitHub Actions 或本地定时任务：

```yaml
# .github/workflows/crawl.yml
name: Crawl Jobs
on:
  schedule:
    - cron: '0 */6 * * *'  # 每6小时运行一次

jobs:
  crawl:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - uses: actions/setup-python@v2
      - run: pip install playwright pinecone-client dashscope
      - run: playwright install chromium
      - run: python pinecone_crawler.py
        env:
          PINECONE_API_KEY: ${{ secrets.PINECONE_API_KEY }}
          DASHSCOPE_API_KEY: ${{ secrets.DASHSCOPE_API_KEY }}
```

---

## 🎯 最终推荐

**开发阶段:**
- 本地用 Edge 测试爬虫
- 数据存到 Pinecone

**生产阶段:**
- Render 只做 API（不爬虫）
- 爬虫在本地/GitHub Actions 定时运行
- 数据通过 Pinecone 共享

这样最简单、最稳定！
