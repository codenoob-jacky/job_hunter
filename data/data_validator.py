"""
数据时效检测器 - 定时检测职位数据有效性

功能：
- 检测 Pinecone 中职位 URL 是否有效
- 删除失效的职位数据
- 统计数据健康度
"""

import requests
from pinecone import Pinecone
import time
import random
from datetime import datetime, timedelta
from typing import List, Dict
import asyncio
import aiohttp

class DataValidator:
    """数据时效检测器"""
    
    def __init__(self, pinecone_api_key: str):
        self.pc = Pinecone(api_key=pinecone_api_key)
        self.index = self.pc.Index("job-search")
        
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        self.stats = {
            "checked": 0,
            "valid": 0,
            "invalid": 0,
            "deleted": 0
        }
    
    def validate_all_data(self, batch_size: int = 50):
        """验证所有数据"""
        print("开始数据时效检测...")
        
        # 获取所有数据
        all_vectors = self._get_all_vectors()
        print(f"总数据量: {len(all_vectors)} 条")
        
        # 分批检测
        for i in range(0, len(all_vectors), batch_size):
            batch = all_vectors[i:i+batch_size]
            print(f"\n检测批次 {i//batch_size + 1}: {len(batch)} 条数据")
            
            invalid_ids = self._check_batch(batch)
            
            # 删除失效数据
            if invalid_ids:
                self._delete_invalid_data(invalid_ids)
            
            # 防止请求过频
            time.sleep(random.uniform(2, 5))
        
        self._print_summary()
    
    def _get_all_vectors(self) -> List[Dict]:
        """获取所有向量数据"""
        vectors = []
        
        # 使用查询获取数据（Pinecone 没有直接的 list_all 方法）
        dummy_vector = [0.1] * 1536
        
        # 分页获取
        for offset in range(0, 10000, 100):  # 假设最多10000条数据
            try:
                results = self.index.query(
                    vector=dummy_vector,
                    top_k=100,
                    include_metadata=True,
                    offset=offset
                )
                
                if not results['matches']:
                    break
                
                vectors.extend(results['matches'])
                
            except Exception as e:
                print(f"获取数据失败: {e}")
                break
        
        return vectors
    
    def _check_batch(self, batch: List[Dict]) -> List[str]:
        """检测一批数据"""
        invalid_ids = []
        
        for vector in batch:
            vector_id = vector['id']
            metadata = vector['metadata']
            url = metadata.get('url', '')
            
            if not url or url == "":
                # 没有URL的数据标记为无效
                invalid_ids.append(vector_id)
                self.stats["invalid"] += 1
                print(f"❌ 无URL: {metadata.get('title', 'Unknown')}")
                continue
            
            # 检测URL有效性
            is_valid = self._check_url(url)
            self.stats["checked"] += 1
            
            if is_valid:
                self.stats["valid"] += 1
                print(f"✅ 有效: {metadata.get('title', 'Unknown')}")
            else:
                self.stats["invalid"] += 1
                invalid_ids.append(vector_id)
                print(f"❌ 失效: {metadata.get('title', 'Unknown')} - {url}")
            
            # 随机延迟（保守模式，避免被封）
            time.sleep(random.uniform(2, 5))
        
        return invalid_ids
    
    def _check_url(self, url: str) -> bool:
        """检测单个URL有效性"""
        try:
            response = requests.get(
                url, 
                headers=self.headers, 
                timeout=10,
                allow_redirects=True
            )
            
            # 检测响应状态
            if response.status_code == 200:
                # 进一步检测页面内容
                content = response.text.lower()
                
                # 如果包含这些关键词，说明职位已失效
                invalid_keywords = [
                    "职位已下线",
                    "职位不存在", 
                    "页面不存在",
                    "404",
                    "职位已关闭"
                ]
                
                for keyword in invalid_keywords:
                    if keyword in content:
                        return False
                
                return True
            
            return False
            
        except Exception as e:
            print(f"URL检测失败: {e}")
            return False
    
    def _delete_invalid_data(self, invalid_ids: List[str]):
        """删除失效数据"""
        if not invalid_ids:
            return
        
        try:
            # 分批删除（Pinecone 限制）
            batch_size = 100
            for i in range(0, len(invalid_ids), batch_size):
                batch = invalid_ids[i:i+batch_size]
                self.index.delete(ids=batch)
                self.stats["deleted"] += len(batch)
                print(f"🗑️ 删除 {len(batch)} 条失效数据")
                time.sleep(1)
                
        except Exception as e:
            print(f"删除失败: {e}")
    
    def _print_summary(self):
        """打印统计摘要"""
        print("\n" + "="*50)
        print("数据时效检测完成")
        print("="*50)
        print(f"检测总数: {self.stats['checked']}")
        print(f"有效数据: {self.stats['valid']}")
        print(f"失效数据: {self.stats['invalid']}")
        print(f"已删除: {self.stats['deleted']}")
        
        if self.stats['checked'] > 0:
            valid_rate = (self.stats['valid'] / self.stats['checked']) * 100
            print(f"数据有效率: {valid_rate:.1f}%")
        
        # 获取清理后的数据量
        try:
            stats = self.index.describe_index_stats()
            total_count = stats.get('total_vector_count', 0)
            print(f"清理后数据量: {total_count} 条")
        except:
            pass
    
    def quick_check(self, sample_size: int = 50):
        """快速抽样检测"""
        print(f"快速抽样检测 {sample_size} 条数据...")
        
        # 随机抽样
        dummy_vector = [random.random() for _ in range(1536)]
        results = self.index.query(
            vector=dummy_vector,
            top_k=sample_size,
            include_metadata=True
        )
        
        invalid_ids = self._check_batch(results['matches'])
        
        if invalid_ids:
            self._delete_invalid_data(invalid_ids)
        
        self._print_summary()


# 使用示例
if __name__ == "__main__":
    PINECONE_API_KEY = "pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx"
    
    validator = DataValidator(PINECONE_API_KEY)
    
    # 选择检测模式
    mode = input("选择模式 (1=全量检测, 2=快速抽样): ")
    
    if mode == "1":
        validator.validate_all_data()
    else:
        validator.quick_check(50)