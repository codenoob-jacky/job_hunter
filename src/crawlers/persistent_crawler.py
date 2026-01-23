"""
持久爬虫服务 - 定时爬取热门岗位

特点：
- 10分钟一次，每次20个职位
- 自动轮换热门关键词
- 持续丰富Pinecone数据库
- 可以后台运行
"""

import asyncio
import time
from datetime import datetime,timedelta
from typing import List
import os
import random

# 尝试导入依赖
try:
    from smart_crawler import SmartCrawler
    from pinecone_crawler import PineconeJobCrawler
    from hot_jobs_analyzer import HotJobsAnalyzer
    CRAWLER_AVAILABLE = True
except ImportError:
    CRAWLER_AVAILABLE = False
    print("爬虫依赖未安装")

class PersistentCrawler:
    """持久爬虫服务"""
    
    def __init__(self):
        self.is_running = False
        self.crawl_count = 0
        self.total_jobs = 0
        self.last_cleanup_time = None  # 上次清洗时间
        
        # 动态热门关键词分析器
        self.hot_analyzer = HotJobsAnalyzer() if CRAWLER_AVAILABLE else None
        
        # 备用关键词列表
        self.fallback_keywords = [
            "Python工程师", "Java工程师", "前端开发", "后端开发",
            "全栈工程师", "产品经理", "数据分析师", "算法工程师",
            "运维工程师", "测试工程师", "UI设计师", "项目经理"
        ]
        
        # 城市列表
        self.cities = ["北京", "上海", "深圳", "杭州", "广州"]
        
        # 热门关键词缓存
        self.current_keywords = []
        self.keywords_update_time = None
        
        # 数据清洗器
        self.data_validator = None
        # 初始化爬虫
        if CRAWLER_AVAILABLE:
            try:
                from data_validator import DataValidator
                self.data_validator = DataValidator(os.getenv("PINECONE_API_KEY", "pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx"))
                print("数据清洗器已启用")
            except ImportError:
                print("数据清洗器不可用")
            self.crawler = SmartCrawler()
            self.pinecone_crawler = PineconeJobCrawler(
                pinecone_api_key=os.getenv("PINECONE_API_KEY", "pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx"),
                dashscope_api_key=os.getenv("DASHSCOPE_API_KEY", "sk-884658c702be4fb28ea9fd6204908690")
            )
            print("持久爬虫初始化成功")
        else:
            print("爬虫不可用")
    
    async def start_crawling(self):
        """启动持久爬虫"""
        if not CRAWLER_AVAILABLE:
            print("爬虫不可用，无法启动")
            return
        
        self.is_running = True
        print(f"持久爬虫启动 - {datetime.now()}")
        print("配置: 10分钟/次, 20个职位/次")
        
        while self.is_running:
            try:
                await self.crawl_batch()
                
                # 检查是否需要数据清洗（每24小时一次）
                await self._check_and_cleanup_data()
                
                # 等待10分钟
                print(f"等待10分钟后继续...")
                await asyncio.sleep(600)  # 10分钟 = 600秒
                
            except KeyboardInterrupt:
                print("\n收到停止信号，正在关闭...")
                self.stop()
                break
            except Exception as e:
                print(f"爬取出错: {e}")
                await asyncio.sleep(60)  # 出错后等待1分钟再试
    
    async def crawl_batch(self):
        """执行一次批量爬取"""
        self.crawl_count += 1
        
        # 获取当前热门关键词
        keywords_pool = self.get_hot_keywords()
        
        # 随机选择关键词和城市
        keywords = random.choice(keywords_pool)
        city = random.choice(self.cities)
        
        print(f"\n=== 第{self.crawl_count}次爬取 ===")
        print(f"时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"目标: {keywords} @ {city}")
        
        try:
            # 使用同步方式调用爬虫
            import asyncio
            loop = asyncio.get_event_loop()
            jobs = await loop.run_in_executor(None, self.crawler.crawl_boss_zhipin, keywords, city, 20)
            
            if jobs:
                print(f"爬取到 {len(jobs)} 个职位，开始上传到Pinecone...")
                
                # 存储到Pinecone（增加错误处理）
                try:
                    await loop.run_in_executor(None, self.pinecone_crawler._save_to_pinecone, jobs)
                    self.total_jobs += len(jobs)
                    print(f"✅ 成功处理 {len(jobs)} 个职位")
                    print(f"📊 累计爬取: {self.total_jobs} 个职位")
                    
                    # 验证Pinecone中的数据
                    try:
                        stats = self.pinecone_crawler.index.describe_index_stats()
                        pinecone_count = stats.get('total_vector_count', 0)
                        print(f"📈 Pinecone总数据: {pinecone_count} 条")
                        
                        # 计算数据丢失率
                        if self.total_jobs > 0:
                            loss_rate = (self.total_jobs - pinecone_count) / self.total_jobs * 100
                            if loss_rate > 10:  # 丢失率超过10%
                                print(f"⚠️ 数据丢失率: {loss_rate:.1f}% (爬取{self.total_jobs} vs 存储{pinecone_count})")
                            else:
                                print(f"✅ 数据完整性良好: 丢失率 {loss_rate:.1f}%")
                    except Exception as e:
                        print(f"⚠️ 无法验证Pinecone数据: {e}")
                        
                except Exception as e:
                    print(f"❌ Pinecone上传失败: {e}")
                    # 不增加total_jobs计数，因为实际没有成功存储
            else:
                print("❌ 未获取到职位")
                
        except Exception as e:
            print(f"❌ 爬取失败: {e}")
            import traceback
            traceback.print_exc()
    
    def get_hot_keywords(self) -> List[str]:
        """获取当前热门关键词"""
        from datetime import datetime, timedelta
        
        # 检查是否需要更新关键词（每2小时更新一次）
        if (not self.current_keywords or 
            not self.keywords_update_time or 
            datetime.now() - self.keywords_update_time > timedelta(hours=2)):
            
            print("🔄 更新热门关键词...")
            
            if self.hot_analyzer:
                try:
                    # 获取实时热门关键词
                    hot_keywords = self.hot_analyzer.get_hot_keywords(15)
                    if hot_keywords:
                        self.current_keywords = hot_keywords
                        self.keywords_update_time = datetime.now()
                        print(f"✅ 获取到 {len(hot_keywords)} 个实时热门关键词")
                        print(f"📋 热门岗位: {', '.join(hot_keywords[:5])}...")
                    else:
                        raise Exception("未获取到热门关键词")
                except Exception as e:
                    print(f"⚠️ 动态获取失败: {e}，使用备用关键词")
                    self.current_keywords = self.fallback_keywords
                    self.keywords_update_time = datetime.now()
            else:
                self.current_keywords = self.fallback_keywords
                self.keywords_update_time = datetime.now()
        
        return self.current_keywords or self.fallback_keywords
    
    async def _check_and_cleanup_data(self):
        """检查并清理过期数据（每24小时一次）"""
        if not self.data_validator:
            return
        
        now = datetime.now()
        
        # 检查是否需要清理（每24小时一次）
        if (not self.last_cleanup_time or 
            now - self.last_cleanup_time > timedelta(hours=24)):
            
            print(f"\n🧹 开始数据清理（上次清理: {self.last_cleanup_time or '从未'}\uff09")
            
            try:
                # 在单独线程中运行清理（避免阻塞爬虫）
                import asyncio
                loop = asyncio.get_event_loop()
                await loop.run_in_executor(None, self.data_validator.quick_check, 100)
                
                self.last_cleanup_time = now
                print(f"✅ 数据清理完成")
                
            except Exception as e:
                print(f"⚠️ 数据清理失败: {e}")
    
    def stop(self):
        """停止爬虫"""
        self.is_running = False
        print(f"持久爬虫已停止")
        print(f"总计爬取: {self.crawl_count} 次, {self.total_jobs} 个职位")
    
    def get_status(self):
        """获取爬虫状态"""
        return {
            "running": self.is_running,
            "crawl_count": self.crawl_count,
            "total_jobs": self.total_jobs,
            "current_keywords": len(self.current_keywords),
            "cities": len(self.cities)
        }

# 全局爬虫实例
persistent_crawler = PersistentCrawler()

async def main():
    """主函数"""
    print("持久爬虫服务")
    print("=" * 40)
    
    if not CRAWLER_AVAILABLE:
        print("❌ 爬虫依赖未安装")
        return
    
    try:
        await persistent_crawler.start_crawling()
    except KeyboardInterrupt:
        print("\n程序被用户中断")
    except Exception as e:
        print(f"程序异常: {e}")
    finally:
        persistent_crawler.stop()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n已安全退出")