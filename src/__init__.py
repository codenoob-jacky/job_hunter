"""Job Hunter - AI求职助手系统

注意: 为避免在 `import src` 时触发大量外部依赖的初始化，
此模块不在顶层导入子模块（避免导入时发生阻塞/失败）。

要访问具体组件，请按需显式导入，例如：
    from src.agents.job_hunter_crew import JobHunterCrew
    from src.crawlers.smart_crawler import SmartCrawler
"""

__version__ = "2.0.0"
__author__ = "Job Hunter Team"

# 不在此处做顶层导入以保持导入轻量。调用方应按需导入子模块。
__all__ = []
