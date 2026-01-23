"""Crawlers package.

注意: 为避免在导入 `src.crawlers` 时加载所有重依赖（Playwright/Pinecone等），
此包不在顶层导入子模块。按需显式导入具体爬虫类，例如：

    from src.crawlers.smart_crawler import SmartCrawler

或

    from src.crawlers.pinecone_crawler import PineconeJobCrawler

这样可以避免在不需要全部功能时触发复杂依赖的初始化。
"""

__all__ = []
