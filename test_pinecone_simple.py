"""
简化版Pinecone测试 - 使用随机向量
"""

from pinecone import Pinecone
import random
import json
from datetime import datetime

def test_pinecone_storage():
    """测试Pinecone存储功能"""
    
    # 连接Pinecone
    pc = Pinecone(api_key='pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx')
    index = pc.Index('job-search')
    
    print("=== Pinecone存储测试 ===")
    
    # 1. 检查当前状态
    stats = index.describe_index_stats()
    print(f"当前向量数: {stats['total_vector_count']}")
    
    # 2. 创建测试职位数据
    test_jobs = [
        {
            "id": "test-python-1",
            "title": "Python高级工程师",
            "company": "字节跳动",
            "salary": "30-50K",
            "city": "北京"
        },
        {
            "id": "test-java-1", 
            "title": "Java开发工程师",
            "company": "阿里巴巴",
            "salary": "25-40K",
            "city": "杭州"
        }
    ]
    
    # 3. 存储数据
    vectors = []
    for job in test_jobs:
        # 使用随机向量（实际应该用embedding）
        vector = [random.random() for _ in range(1024)]
        
        vectors.append({
            "id": job["id"],
            "values": vector,
            "metadata": {
                "title": job["title"],
                "company": job["company"],
                "salary": job["salary"],
                "city": job["city"],
                "posted_date": datetime.now().strftime("%Y-%m-%d"),
                "source": "测试数据"
            }
        })
    
    print(f"存储 {len(vectors)} 个测试职位...")
    index.upsert(vectors=vectors)
    
    # 4. 等待索引更新
    import time
    time.sleep(5)
    
    # 5. 验证存储
    stats = index.describe_index_stats()
    print(f"存储后向量数: {stats['total_vector_count']}")
    
    # 6. 测试查询
    print("\n测试查询...")
    query_vector = [random.random() for _ in range(1024)]
    
    results = index.query(
        vector=query_vector,
        top_k=5,
        include_metadata=True
    )
    
    print(f"查询结果: {len(results['matches'])} 个匹配")
    for i, match in enumerate(results['matches'], 1):
        metadata = match['metadata']
        print(f"{i}. {metadata['title']} @ {metadata['company']}")
        print(f"   薪资: {metadata['salary']} | 相似度: {match['score']:.3f}")
    
    return len(results['matches']) > 0

if __name__ == "__main__":
    success = test_pinecone_storage()
    print(f"\n测试结果: {'成功' if success else '失败'}")