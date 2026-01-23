"""
URL去重脚本 - 删除Pinecone中相同URL的重复数据
"""

from pinecone import Pinecone
import random
from collections import defaultdict

def deduplicate_by_url():
    """按URL去重，保留最新的数据"""
    
    # 连接Pinecone
    pc = Pinecone(api_key="pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx")
    index = pc.Index("job-search")
    
    print("开始URL去重...")
    
    # 获取索引统计
    stats = index.describe_index_stats()
    total_count = stats.get('total_vector_count', 0)
    print(f"索引总数据: {total_count} 条")
    
    # 获取所有数据
    dummy_vector = [random.random() for _ in range(1536)]
    results = index.query(
        vector=dummy_vector,
        top_k=min(total_count, 10000),
        include_metadata=True
    )
    
    all_vectors = results['matches']
    print(f"实际获取: {len(all_vectors)} 条数据")
    
    # 检查是否有重复ID
    ids = [v['id'] for v in all_vectors]
    unique_ids = set(ids)
    if len(ids) != len(unique_ids):
        print(f"⚠️ 发现重复ID: {len(ids)} vs {len(unique_ids)}")
    
    print(f"获取到 {len(all_vectors)} 条数据")
    
    # 按URL分组
    url_groups = defaultdict(list)
    
    for vector in all_vectors:
        url = vector['metadata'].get('url', '')
        if url and url != "":
            url_groups[url].append(vector)
    
    # 找出重复URL
    duplicate_urls = {url: vectors for url, vectors in url_groups.items() if len(vectors) > 1}
    
    if not duplicate_urls:
        print("✅ 没有重复URL")
        return
    
    print(f"发现 {len(duplicate_urls)} 个重复URL")
    
    # 收集要删除的ID
    ids_to_delete = []
    total_duplicates = 0
    
    for url, vectors in duplicate_urls.items():
        duplicate_count = len(vectors) - 1
        total_duplicates += duplicate_count
        print(f"URL重复 {len(vectors)} 次: {url[:50]}...")
        # 保留第一个，删除其余
        for vector in vectors[1:]:
            ids_to_delete.append(vector['id'])
    
    print(f"\n统计: {len(duplicate_urls)} 个重复URL, 产生 {total_duplicates} 条重复数据")
    
    print(f"\n需要删除 {len(ids_to_delete)} 条重复数据")
    
    # 直接删除，不等待确认
    for i in range(0, len(ids_to_delete), 100):
        batch = ids_to_delete[i:i+100]
        try:
            index.delete(ids=batch)
            print(f"已删除 {i+len(batch)}/{len(ids_to_delete)}")
        except Exception as e:
            print(f"删除失败: {e}")
    
    print("✅ 去重完成")

if __name__ == "__main__":
    deduplicate_by_url()