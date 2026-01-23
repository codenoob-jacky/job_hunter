# Job Hunter 项目结构说明

## 📁 新目录结构

```
job_hunter/
├── src/                          # 核心源代码
│   ├── __init__.py
│   ├── crawlers/                 # 爬虫模块
│   │   ├── __init__.py
│   │   ├── smart_crawler.py      # 智能爬虫（支持多个浏览器）
│   │   ├── pinecone_crawler.py   # Pinecone向量爬虫
│   │   ├── persistent_crawler.py # 持久爬虫（定时爬取）
│   │   ├── real_crawler.py       # 实时爬虫
│   │   └── multi_site_crawler.py # 多站点爬虫
│   │
│   ├── agents/                   # AI Agent模块
│   │   ├── __init__.py
│   │   ├── job_hunter_crew.py    # Multi-Agent 求职助手
│   │   └── resume_analyzer.py    # 简历分析 Agent
│   │
│   ├── tools/                    # 工具模块
│   │   ├── __init__.py
│   │   ├── env_detector.py       # 环境检测（本地vs云端）
│   │   ├── hot_jobs_analyzer.py  # 热门岗位分析
│   │   ├── job_search_tool.py    # 职位搜索工具
│   │   └── job_search_tool_v2.py # 职位搜索工具v2
│   │
│   └── services/                 # 服务层
│       ├── __init__.py
│       ├── app.py                # FastAPI 主服务
│       └── app_with_crawler.py   # 带爬虫的FastAPI服务
│
├── tests/                        # 测试模块
│   ├── test_crawler.py           # 爬虫测试
│   ├── test_pinecone.py          # Pinecone测试
│   ├── test_pinecone_simple.py   # 简单连接测试
│   ├── test_job_details.py       # 职位详情爬取测试
│   ├── test_multi_crawler.py     # 多站点爬虫测试
│   └── test_simple_details.py    # 简单详情测试
│
├── data/                         # 数据处理脚本
│   ├── url_dedup.py             # URL去重
│   ├── pinecone_dedup.py        # Pinecone去重
│   └── data_validator.py        # 数据验证
│
├── scripts/                      # 辅助脚本
│   ├── debug_crawler.py         # 爬虫调试
│   ├── delete_example_data.py   # 删除示例数据
│   ├── fix_data_loss.py         # 修复数据丢失
│   ├── hybrid_job_source.py     # 混合职位源
│   ├── hybrid_simple.py         # 简单混合职位
│   ├── analyze_structure.py     # 分析结构
│   ├── check_pinecone_urls.py   # 检查Pinecone URL
│   └── organize_files.py        # 文件整合脚本
│
├── docs/                         # 文档
│   ├── README.md                # 项目说明
│   ├── CRAWLER_GUIDE.md         # 爬虫使用指南
│   ├── CRAWLER_QUICKSTART.md    # 爬虫快速开始
│   ├── PINECONE_GUIDE.md        # Pinecone使用指南
│   ├── INSTALL.md               # 安装说明
│   └── RENDER_DEPLOY.md         # Render部署说明
│
├── config/                       # 配置文件
│   └── (配置文件位置)
│
├── requirements.txt             # 生产依赖
├── requirements-render.txt      # Render部署依赖
├── .env.example                 # 环境变量示例
├── index.html                   # 前端页面
└── README.md                    # 项目主说明
```

## 🚀 使用说明

### 导入方式

**旧方式（不推荐）：**
```python
from smart_crawler import SmartCrawler
from job_hunter_crew import JobHunterCrew
```

**新方式（推荐）：**
```python
from src.crawlers import SmartCrawler
from src.agents import JobHunterCrew
from src.tools import get_browser_config, HotJobsAnalyzer
```

**或从顶层导入：**
```python
from src import JobHunterCrew, SmartCrawler, PineconeJobCrawler
```

### 启动服务

```bash
# 启动 FastAPI 服务
python -m uvicorn src.services.app:app --reload

# 启动持久爬虫
python -m src.crawlers.persistent_crawler
```

### 运行测试

```bash
# 运行爬虫测试
python tests/test_crawler.py

# 运行Pinecone测试
python tests/test_pinecone_simple.py
```

### 数据处理

```bash
# URL去重
python data/url_dedup.py

# 数据验证
python data/data_validator.py
```

## 📦 模块说明

### `src/crawlers/` - 爬虫模块
- **SmartCrawler**: 智能爬虫，自动适配本地/云端环境
- **PineconeJobCrawler**: 向量爬虫，支持语义搜索
- **PersistentCrawler**: 定时爬虫，支持后台运行
- **RealCrawler**: 实时爬虫
- **MultiSiteCrawler**: 多站点爬虫

### `src/agents/` - AI Agent模块
- **JobHunterCrew**: 4-Agent求职助手系统
  - 简历分析Agent
  - 职位匹配Agent
  - 简历优化Agent
  - 面试教练Agent
- **ResumeAnalyzer**: 独立的简历分析工具

### `src/tools/` - 工具模块
- **env_detector**: 环境检测（本地vs Render）
- **HotJobsAnalyzer**: 实时热门岗位分析
- **JobSearchTool**: 职位搜索工具
- **JobSearchToolV2**: 增强版职位搜索

### `src/services/` - 服务层
- **app.py**: FastAPI主服务
  - `/api/job/analyze` - 求职分析
  - `/api/job/upload-resume` - 简历上传
  - `/health` - 健康检查

### `tests/` - 测试模块
- 爬虫功能测试
- Pinecone连接测试
- 职位详情爬取测试
- 多站点爬虫测试

### `data/` - 数据处理
- URL去重工具
- Pinecone去重工具
- 数据验证工具

### `scripts/` - 辅助脚本
- 爬虫调试工具
- 数据清理工具
- 结构分析工具
- 文件整合工具

### `docs/` - 文档
- 爬虫使用指南
- Pinecone使用指南
- 快速开始指南
- 部署指南

## 🔧 环境变量

创建 `.env` 文件：

```bash
# DashScope API Key (通义千问)
DASHSCOPE_API_KEY=sk-xxxxx

# Pinecone API Key
PINECONE_API_KEY=pcsk_xxxxx

# Render环境标识
RENDER=true  # 或 false

# 其他配置
DEBUG=false
LOG_LEVEL=INFO
```

## 📝 迁移指南

如果你有旧代码需要更新：

```python
# 旧代码
from smart_crawler import SmartCrawler
from job_hunter_crew import JobHunterCrew

# 新代码
from src.crawlers import SmartCrawler
from src.agents import JobHunterCrew
```

## ✅ 优势

✨ **更清晰的项目结构**
- 按功能分类，便于维护和扩展

📦 **更好的包管理**
- 支持 `from src import ...` 导入
- 便于发布为Python包

🚀 **更易于部署**
- 便于Docker容器化
- 支持多环境配置

🧪 **更方便的测试**
- 独立的测试目录
- 便于CI/CD集成

📚 **更好的文档**
- 集中管理所有文档
- 清晰的使用说明

## ⚠️ 注意事项

1. **原始文件**：根目录下的旧文件暂时保留，可以逐步清理
2. **导入更新**：确保所有文件的导入语句都已更新
3. **配置文件**：检查所有配置是否指向新的路径
4. **测试验证**：运行测试确保所有功能正常

## 🎯 下一步

1. ✅ 验证所有导入语句
2. ✅ 运行测试确保功能正常
3. ✅ 清理根目录下的旧文件
4. ✅ 更新 git 配置（.gitignore）
5. ✅ 提交代码变更

---

**项目整合完成！** 🎉
