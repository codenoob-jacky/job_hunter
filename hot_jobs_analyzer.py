"""
动态热门岗位获取器 - 实时分析招聘网站热门职位
"""

import requests
from bs4 import BeautifulSoup
from typing import List, Dict
import json
import time
import random
from datetime import datetime, timedelta

class HotJobsAnalyzer:
    """热门岗位分析器"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.cache = {}
        self.cache_duration = 3600  # 1小时缓存
    
    def get_hot_keywords(self, limit: int = 15) -> List[str]:
        """获取热门关键词"""
        # 检查缓存
        cache_key = "hot_keywords"
        if self._is_cache_valid(cache_key):
            return self.cache[cache_key]["data"]
        
        hot_keywords = []
        
        # 方法1: 从Boss直聘热门搜索获取
        boss_keywords = self._get_boss_hot_keywords()
        hot_keywords.extend(boss_keywords)
        
        # 方法2: 从拉勾网热门标签获取
        lagou_keywords = self._get_lagou_hot_keywords()
        hot_keywords.extend(lagou_keywords)
        
        # 方法3: 从智联招聘热门职位获取
        zhilian_keywords = self._get_zhilian_hot_keywords()
        hot_keywords.extend(zhilian_keywords)
        
        # 去重并排序
        unique_keywords = list(set(hot_keywords))
        
        # 如果获取失败，使用备用热门岗位
        if len(unique_keywords) < 5:
            unique_keywords = self._get_fallback_keywords()
        
        # 缓存结果
        self.cache[cache_key] = {
            "data": unique_keywords[:limit],
            "timestamp": datetime.now()
        }
        
        print(f"获取到 {len(unique_keywords)} 个热门关键词")
        return unique_keywords[:limit]
    
    def _get_boss_hot_keywords(self) -> List[str]:
        """从Boss直聘获取热门关键词"""
        try:
            # Boss直聘首页热门搜索
            url = "https://www.zhipin.com/"
            response = requests.get(url, headers=self.headers, timeout=5)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                keywords = []
                
                # 查找热门搜索标签
                selectors = [
                    '.hot-search a',
                    '.search-hot a', 
                    '.hot-tag a',
                    '[class*="hot"] a'
                ]
                
                for selector in selectors:
                    elements = soup.select(selector)
                    for elem in elements:
                        text = elem.get_text().strip()
                        if text and len(text) < 20 and self._is_job_keyword(text):
                            keywords.append(text)
                
                return keywords[:8]
        except Exception as e:
            print(f"Boss直聘热门关键词获取失败: {e}")
        return []
    
    def _get_lagou_hot_keywords(self) -> List[str]:
        """从拉勾网获取热门关键词"""
        try:
            # 拉勾网首页热门职位
            url = "https://www.lagou.com/"
            response = requests.get(url, headers=self.headers, timeout=5)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                keywords = []
                
                # 查找热门职位标签
                selectors = [
                    '.hot-search a',
                    '.position-hot a',
                    '[class*="hot"] a'
                ]
                
                for selector in selectors:
                    elements = soup.select(selector)
                    for elem in elements:
                        text = elem.get_text().strip()
                        if text and len(text) < 20 and self._is_job_keyword(text):
                            keywords.append(text)
                
                return keywords[:8]
        except Exception as e:
            print(f"拉勾网热门关键词获取失败: {e}")
        return []
    
    def _get_zhilian_hot_keywords(self) -> List[str]:
        """从智联招聘获取热门关键词"""
        try:
            # 智联招聘热门职位
            url = "https://www.zhaopin.com/"
            response = requests.get(url, headers=self.headers, timeout=5)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                keywords = []
                
                # 查找热门职位标签
                selectors = [
                    '.hot-position a',
                    '.position-hot a',
                    '[class*="hot"] span'
                ]
                
                for selector in selectors:
                    elements = soup.select(selector)
                    for elem in elements:
                        text = elem.get_text().strip()
                        if text and len(text) < 20 and self._is_job_keyword(text):
                            keywords.append(text)
                
                return keywords[:8]
        except Exception as e:
            print(f"智联招聘热门关键词获取失败: {e}")
        return []
    
    def _is_job_keyword(self, text: str) -> bool:
        """判断是否为有效的职位关键词"""
        if not text or len(text) < 2 or len(text) > 15:
            return False
        
        # 职位相关关键词
        job_indicators = [
            '工程师', '开发', '设计师', '经理', '专员', '主管', 
            '总监', '架构师', '分析师', '运营', '产品', '测试',
            'Java', 'Python', 'PHP', 'Go', 'C++', 'JavaScript',
            '前端', '后端', '全栈', '移动端', 'iOS', 'Android',
            '数据', '算法', 'AI', '人工智能', '机器学习',
            'UI', 'UE', 'UX', '视觉', '交互'
        ]
        
        # 排除词
        exclude_words = [
            '招聘', '求职', '简历', '面试', '薪资', '福利',
            '公司', '企业', '职场', '工作', '兼职', '实习'
        ]
        
        # 检查是否包含职位指示词
        has_job_indicator = any(indicator in text for indicator in job_indicators)
        
        # 检查是否包含排除词
        has_exclude_word = any(exclude in text for exclude in exclude_words)
        
        return has_job_indicator and not has_exclude_word
    
    def _get_fallback_keywords(self) -> List[str]:
        """备用热门关键词（基于市场趋势）"""
        return [
            "Python工程师", "Java工程师", "前端开发工程师", 
            "算法工程师", "数据分析师", "产品经理",
            "UI设计师", "后端开发", "全栈工程师",
            "测试工程师", "运维工程师", "项目经理",
            "人工智能工程师", "大数据工程师", "云计算工程师"
        ]
    
    def _is_cache_valid(self, key: str) -> bool:
        """检查缓存是否有效"""
        if key not in self.cache:
            return False
        
        cache_time = self.cache[key]["timestamp"]
        return (datetime.now() - cache_time).seconds < self.cache_duration
    
    def get_trending_analysis(self) -> Dict:
        """获取趋势分析"""
        hot_keywords = self.get_hot_keywords(20)
        
        # 分析关键词类型
        categories = {
            "技术类": [],
            "管理类": [],
            "设计类": [],
            "数据类": [],
            "其他": []
        }
        
        for keyword in hot_keywords:
            if any(tech in keyword for tech in ['工程师', '开发', 'Java', 'Python', '前端', '后端']):
                categories["技术类"].append(keyword)
            elif any(mgmt in keyword for mgmt in ['经理', '总监', '主管', '产品']):
                categories["管理类"].append(keyword)
            elif any(design in keyword for design in ['设计师', 'UI', 'UX', '视觉']):
                categories["设计类"].append(keyword)
            elif any(data in keyword for data in ['数据', '算法', 'AI', '分析师']):
                categories["数据类"].append(keyword)
            else:
                categories["其他"].append(keyword)
        
        return {
            "total_keywords": len(hot_keywords),
            "categories": categories,
            "top_keywords": hot_keywords[:10],
            "update_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

# 使用示例
if __name__ == "__main__":
    analyzer = HotJobsAnalyzer()
    
    print("获取实时热门岗位...")
    hot_keywords = analyzer.get_hot_keywords(15)
    
    print(f"\n热门关键词 ({len(hot_keywords)}个):")
    for i, keyword in enumerate(hot_keywords, 1):
        print(f"  {i}. {keyword}")
    
    print("\n趋势分析:")
    analysis = analyzer.get_trending_analysis()
    for category, keywords in analysis["categories"].items():
        if keywords:
            print(f"  {category}: {', '.join(keywords[:3])}")