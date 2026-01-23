# 📦 依赖安装指南

## 🎯 两种部署方式

### 方式1: 本地开发（完整功能）

包含爬虫功能，可以实时爬取职位。

```bash
# 安装所有依赖
pip install -r requirements.txt

# 安装浏览器（重要！）
playwright install chromium

# 如果要用 Edge（Windows）
playwright install msedge
```

**包含功能：**
- ✅ Multi-Agent 求职助手
- ✅ 爬虫（Playwright + BeautifulSoup）
- ✅ Pinecone 向量存储
- ✅ FastAPI 服务

---

### 方式2: Render 部署（仅 API）

不包含爬虫，只从 Pinecone 读取数据。

```bash
# 使用精简版依赖
pip install -r requirements-render.txt
```

**包含功能：**
- ✅ Multi-Agent 求职助手
- ✅ Pinecone 向量存储（读取）
- ✅ FastAPI 服务
- ❌ 爬虫（不需要）

---

## 📋 依赖说明

### 核心依赖（必需）

| 包 | 版本 | 用途 |
|---|---|---|
| `crewai` | >=0.28.0 | Multi-Agent 框架 |
| `langchain` | >=0.1.0 | AI 应用框架 |
| `langchain-core` | >=0.1.0 | LangChain 核心 |
| `langchain-community` | >=0.0.20 | 社区集成 |
| `fastapi` | >=0.109.0 | Web 框架 |
| `uvicorn` | >=0.27.0 | ASGI 服务器 |
| `pydantic` | >=2.6.0 | 数据验证 |
| `python-dotenv` | >=1.0.0 | 环境变量 |
| `dashscope` | >=1.14.0 | 通义千问 SDK |
| `python-multipart` | >=0.0.6 | 文件上传 |
| `pinecone-client` | >=3.0.0 | 向量数据库 |

### 爬虫依赖（可选）

| 包 | 版本 | 用途 |
|---|---|---|
| `playwright` | >=1.40.0 | 浏览器自动化 |
| `beautifulsoup4` | >=4.12.0 | HTML 解析 |
| `apscheduler` | >=3.10.0 | 定时任务 |

---

## 🚀 推荐安装流程

### 本地开发

```bash
# 1. 创建虚拟环境
python -m venv venv

# 2. 激活虚拟环境
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 安装浏览器
playwright install chromium msedge

# 5. 配置环境变量
copy .env.example .env
# 编辑 .env 文件，填入 API Keys

# 6. 测试
python env_detector.py
python smart_crawler.py
```

### Render 部署

在 Render Dashboard 配置：

**Build Command:**
```bash
pip install -r requirements-render.txt
```

**Start Command:**
```bash
uvicorn app:app --host 0.0.0.0 --port $PORT
```

**Environment Variables:**
```
PINECONE_API_KEY=your-key
DASHSCOPE_API_KEY=your-key
```

---

## 🔧 常见问题

### Q: playwright install 失败？

```bash
# 方案1: 使用国内镜像
set PLAYWRIGHT_DOWNLOAD_HOST=https://npmmirror.com/mirrors/playwright/

# 方案2: 手动下载
playwright install --with-deps chromium
```

### Q: Render 上需要 playwright 吗？

**不需要！** 使用 `requirements-render.txt`，不包含爬虫依赖。

爬虫在本地运行，数据存到 Pinecone，Render 只读取。

### Q: 如何在 Render 上运行爬虫？

**不推荐！** 但如果一定要：

1. 使用 Docker 部署
2. 使用 `requirements.txt`（完整版）
3. 添加 Playwright 安装命令

参考 `RENDER_DEPLOY.md` 的 Docker 方案。

---

## 📊 依赖大小对比

| 方案 | 依赖数量 | 安装大小 | 安装时间 |
|------|---------|---------|---------|
| **完整版** | 13个 | ~500MB | ~5分钟 |
| **精简版** | 11个 | ~200MB | ~2分钟 |

---

## 🎯 最佳实践

### 开发阶段
```bash
pip install -r requirements.txt
playwright install msedge  # Windows 用 Edge
```

### 生产阶段
```bash
# 本地：运行爬虫
pip install -r requirements.txt
python smart_crawler.py

# Render：只部署 API
pip install -r requirements-render.txt
```

---

## 📝 .env 配置示例

创建 `.env` 文件：

```env
# 通义千问 API Key
DASHSCOPE_API_KEY=sk-xxxxxx

# Pinecone API Key
PINECONE_API_KEY=pcsk-xxxxxx

# 环境标识（可选）
RENDER=false
IS_PRODUCTION=false
```

---

## ✅ 验证安装

```bash
# 检查依赖
pip list

# 检查环境
python env_detector.py

# 测试爬虫（如果安装了 playwright）
python smart_crawler.py

# 测试 API
python app.py
# 访问 http://localhost:8000
```

完成！🎉
