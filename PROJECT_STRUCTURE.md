# Job Hunter 项目结构

## 📁 目录结构

```
job_hunter/
├── src/                    # 核心源码
│   ├── agents/            # AI 代理
│   │   ├── job_hunter_crew.py      # 主要 AI 代理
│   │   ├── resume_analyzer.py      # 简历分析器
│   │   └── hot_jobs_analyzer.py    # 热门职位分析器
│   ├── crawlers/          # 爬虫模块
│   │   ├── pinecone_crawler.py     # Pinecone 向量爬虫
│   │   ├── multi_site_crawler.py   # 多站点爬虫
│   │   ├── persistent_crawler.py   # 持久化爬虫
│   │   ├── real_crawler.py         # 真实爬虫
│   │   └── smart_crawler.py        # 智能爬虫
│   ├── tools/             # 工具模块
│   │   ├── job_search_tool.py      # 职位搜索工具
│   │   ├── job_search_tool_v2.py   # 职位搜索工具 v2
│   │   └── stock_data_tool.py      # 股票数据工具
│   └── services/          # 服务模块
├── scripts/               # 工具脚本
│   ├── analyze_structure.py        # 结构分析
│   ├── check_pinecone_urls.py      # Pinecone URL 检查
│   ├── debug_crawler.py            # 爬虫调试
│   ├── delete_example_data.py      # 删除示例数据
│   ├── fix_data_loss.py            # 修复数据丢失
│   ├── hybrid_job_source.py        # 混合职位源
│   ├── hybrid_simple.py            # 简单混合
│   ├── organize_files.py           # 文件整理
│   ├── run_crawler.py              # 运行爬虫
│   ├── salary_extraction_guide.py  # 薪资提取指南
│   ├── show_structure.py           # 显示结构
│   ├── update_imports.py           # 更新导入
│   └── env_detector.py             # 环境检测
├── tests/                 # 测试文件
│   ├── test_crawler.py             # 爬虫测试
│   ├── test_job_details.py         # 职位详情测试
│   ├── test_multi_crawler.py       # 多爬虫测试
│   ├── test_pinecone.py            # Pinecone 测试
│   ├── test_pinecone_simple.py     # Pinecone 简单测试
│   ├── test_simple_details.py      # 简单详情测试
│   ├── test_fixes.py               # 修复测试
│   ├── test_url_accessibility.py   # URL 可访问性测试
│   ├── test_url_generation.py      # URL 生成测试
│   └── test_vector_issue.py        # 向量问题测试
├── docs/                  # 文档
│   ├── README.md                   # 主要文档
│   ├── INSTALL.md                  # 安装指南
│   ├── CRAWLER_GUIDE.md            # 爬虫指南
│   ├── CRAWLER_QUICKSTART.md       # 爬虫快速开始
│   ├── PINECONE_GUIDE.md           # Pinecone 指南
│   ├── RENDER_DEPLOY.md            # Render 部署指南
│   ├── BUG_FIXES.md                # Bug 修复
│   ├── CLEANUP.md                  # 清理指南
│   ├── INTEGRATION_COMPLETE.md     # 集成完成
│   ├── PROJECT_STRUCTURE.md        # 项目结构
│   ├── BUG2_URL_TEST_REPORT.md     # Bug2 URL 测试报告
│   ├── FIXES_EXECUTION_GUIDE.md    # 修复执行指南
│   ├── FIX_COMPLETION_REPORT.md    # 修复完成报告
│   ├── SALARY_EXTRACTION_IMPROVEMENT.md # 薪资提取改进
│   └── VECTOR_DUPLICATE_FIX.md     # 向量重复修复
├── data/                  # 数据文件
│   ├── data_validator.py           # 数据验证器
│   ├── pinecone_dedup.py           # Pinecone 去重
│   ├── url_dedup.py                # URL 去重
│   ├── fetch_details.py            # 获取详情
│   ├── jobs_20260119_173644.json   # 职位数据
│   ├── job_detail_test.json        # 职位详情测试
│   └── jobs.db                     # 职位数据库
├── temp/                  # 临时和调试文件
│   ├── debug_boss_html.py          # Boss 直聘 HTML 调试
│   ├── debug_crawler.py            # 爬虫调试
│   ├── debug_pinecone_search.py    # Pinecone 搜索调试
│   ├── analyze_real_html.py        # 真实 HTML 分析
│   ├── analyze_structure.py        # 结构分析
│   ├── check_imports.py            # 检查导入
│   ├── check_pinecone_urls.py      # 检查 Pinecone URL
│   ├── diagnose_salary_extraction.py # 诊断薪资提取
│   ├── extract_real_html.py        # 提取真实 HTML
│   ├── inspect_real_html.py        # 检查真实 HTML
│   ├── quick_html_check.py         # 快速 HTML 检查
│   ├── verify_fixes.py             # 验证修复
│   ├── boss_page.html              # Boss 页面
│   └── html_analysis.txt           # HTML 分析
├── config/                # 配置文件
├── .github/               # GitHub 配置
│   └── workflows/         # GitHub Actions
│       └── crawl-jobs.yml # 爬取职位工作流
├── .env.example           # 环境变量示例
├── .gitattributes         # Git 属性
├── app.py                 # 主应用
├── app_with_crawler.py    # 带爬虫的应用
├── index.html             # 主页面
├── requirements.txt       # Python 依赖
└── requirements-render.txt # Render 部署依赖
```

## 🚀 快速开始

1. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

2. **配置环境变量**
   ```bash
   cp .env.example .env
   # 编辑 .env 文件，填入你的 API 密钥
   ```

3. **运行应用**
   ```bash
   python app.py
   ```

## 📖 主要模块说明

- **src/crawlers/**: 各种爬虫实现，支持多个招聘网站
- **src/agents/**: AI 代理，用于智能分析和推荐
- **src/tools/**: 工具模块，提供搜索和数据处理功能
- **scripts/**: 实用脚本，用于维护和调试
- **tests/**: 测试文件，确保代码质量
- **docs/**: 详细文档，包含使用指南和部署说明

## 🔧 开发指南

- 新增爬虫：在 `src/crawlers/` 目录下创建
- 新增工具：在 `src/tools/` 目录下创建
- 新增测试：在 `tests/` 目录下创建
- 更新文档：在 `docs/` 目录下维护

## 📝 注意事项

- `temp/` 目录包含调试和临时文件，可以定期清理
- `data/` 目录包含重要的数据文件，请谨慎操作
- 部署时使用 `requirements-render.txt` 而不是 `requirements.txt`