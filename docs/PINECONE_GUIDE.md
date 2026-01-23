# 🚀 Pinecone 版本 - 快速开始

## 🎯 为什么用 Pinecone？

### SQLite vs Pinecone

| 特性 | SQLite | Pinecone |
|------|--------|----------|
| **搜索方式** | 关键词匹配 | 语义理解 |
| **存储位置** | 本地文件 | 云端 |
| **扩展性** | 有限 | 无限 |
| **智能程度** | ⭐⭐ | ⭐⭐⭐⭐⭐ |

### 语义搜索示例

```python
# 用户搜索："后端开发 高薪 大厂"

# SQLite: 只能精确匹配 "后端开发"
# 结果: 后端开发工程师 ✅

# Pinecone: 理解语义
# 结果: 
#   - Python高级工程师 ✅ (后端)
#   - Java架构师 ✅ (后端+高薪)
#   - 阿里巴巴后端 ✅ (大厂)
```

---

## 📦 安装配置

### 1. 安装依赖
```bash
pip install pinecone-client dashscope playwright beautifulsoup4
playwright install chromium
```

### 2. 获取 Pinecone API Key

1. 访问 https://www.pinecone.io/
2. 注册账号（免费版足够）
3. 创建 API Key
4. 复制 Key

### 3. 配置环境变量

```bash
# Windows
set PINECONE_API_KEY=your-pinecone-key
set DASHSCOPE_API_KEY=sk-xxxxxx

# Linux/Mac
export PINECONE_API_KEY=your-pinecone-key
export DASHSCOPE_API_KEY=sk-xxxxxx
```

---

## 🚀 使用方法

### 方式1：测试爬虫 + Pinecone

```bash
python pinecone_crawler.py
```

**会发生什么：**
```
1. 爬取 Boss直聘 职位
2. 生成向量（通义千问 Embedding）
3. 上传到 Pinecone
4. 测试语义搜索
```

### 方式2：集成到 Multi-Agent

```python
from job_search_tool_v2 import JobSearchTool

# 初始化（自动连接 Pinecone）
tool = JobSearchTool(
    pinecone_api_key="your-key",
    dashscope_api_key="your-key"
)

# 语义搜索
jobs = tool.search_jobs("Python后端 高薪", "北京", 5)

# 结果会包含相似度分数
for job in jobs:
    print(f"{job['title']} - 匹配度: {job['similarity_score']}")
```

---

## 🎨 工作流程

```
用户输入简历
    ↓
简历分析 Agent
    ↓
提取关键词："Python、3年经验、后端"
    ↓
生成查询向量（Embedding）
    ↓
Pinecone 语义搜索
    ↓
返回最匹配的职位（带相似度分数）
    ↓
职位匹配 Agent（使用真实数据）
    ↓
简历优化 Agent
    ↓
面试准备 Agent
```

---

## 💡 核心优势

### 1. 语义理解

```python
# 用户搜索
query = "想找个轻松的工作"

# Pinecone 理解为
# → 弹性工作制
# → 不加班
# → work-life balance
```

### 2. 自动去重

```python
# 同一个职位，不同来源
job1 = "Python工程师 @ 阿里巴巴"  # Boss直聘
job2 = "Python开发 @ 阿里巴巴"    # 拉勾网

# Pinecone 自动识别为同一职位（向量相似度 > 0.95）
```

### 3. 实时更新

```python
# 第一次搜索
jobs = tool.search_jobs("Python")  # 从 Pinecone 查询

# 数据不足？自动爬取
crawler.crawl_boss_zhipin("Python")  # 爬取新数据
# → 自动存入 Pinecone

# 第二次搜索
jobs = tool.search_jobs("Python")  # 包含新数据
```

---

## 📊 数据结构

### Pinecone 中的数据

```json
{
  "id": "abc123",
  "values": [0.1, 0.2, ..., 0.9],  // 1536维向量
  "metadata": {
    "title": "Python高级工程师",
    "company": "字节跳动",
    "salary": "30-50K",
    "city": "北京",
    "experience": "3-5年",
    "education": "本科",
    "posted_date": "2024-01-15",
    "url": "https://..."
  }
}
```

### 搜索结果

```python
{
  "title": "Python高级工程师",
  "company": "字节跳动",
  "salary": "30-50K",
  "similarity_score": 0.92,  # 相似度分数
  ...
}
```

---

## 🔧 高级功能

### 1. 过滤搜索

```python
# 只搜索北京的职位
jobs = crawler.semantic_search(
    query="Python工程师",
    city="北京",
    top_k=10
)
```

### 2. 混合搜索（语义 + 关键词）

```python
# 语义搜索 + 薪资过滤
jobs = crawler.semantic_search("后端开发")
high_salary_jobs = [j for j in jobs if "30K" in j['salary']]
```

### 3. 定时更新

```python
from apscheduler.schedulers.background import BackgroundScheduler

scheduler = BackgroundScheduler()

# 每小时爬取一次
scheduler.add_job(
    crawler.crawl_boss_zhipin,
    'interval',
    hours=1,
    args=["Python工程师", "北京", 20]
)

scheduler.start()
```

---

## 💰 成本估算

### Pinecone 免费版
- 1个索引
- 100万向量
- 足够存储 **10万个职位**

### 通义千问 Embedding
- ¥0.0007 / 1K tokens
- 1个职位 ≈ 100 tokens
- 1万个职位 ≈ ¥7

**总成本：几乎免费！**

---

## 🆚 对比方案

| 方案 | 成本 | 智能度 | 维护成本 |
|------|------|--------|----------|
| **SQLite** | 免费 | ⭐⭐ | 低 |
| **Pinecone** | 免费 | ⭐⭐⭐⭐⭐ | 低 |
| **Elasticsearch** | 自建 | ⭐⭐⭐⭐ | 高 |
| **官方API** | 付费 | ⭐⭐⭐⭐⭐ | 低 |

---

## 🎯 最佳实践

### 开发阶段
```python
# 使用模拟数据（快速测试）
tool = JobSearchTool()  # 不传 API Key
```

### 测试阶段
```python
# 小规模爬取 + Pinecone
crawler.crawl_boss_zhipin("Python", limit=10)
```

### 生产阶段
```python
# 定时爬取 + Pinecone + 缓存
scheduler.add_job(crawl_all, 'interval', hours=1)
```

---

## 🐛 常见问题

### Q: Pinecone 连接失败？
```python
# 检查 API Key
print(os.getenv("PINECONE_API_KEY"))

# 检查网络（可能需要代理）
```

### Q: 向量生成失败？
```python
# 检查通义千问 API Key
print(os.getenv("DASHSCOPE_API_KEY"))
```

### Q: 搜索结果不准确？
```python
# 调整 top_k 参数
jobs = crawler.semantic_search(query, top_k=20)  # 增加结果数量

# 或者优化查询文本
query = "Python后端开发 3年经验 北京"  # 更具体
```

---

## 🚀 下一步

1. **测试爬虫**: `python pinecone_crawler.py`
2. **测试搜索**: `python job_search_tool_v2.py`
3. **集成系统**: 修改 `job_hunter_crew.py` 使用新工具
4. **部署上线**: 添加定时任务

有问题随时问！🎉
