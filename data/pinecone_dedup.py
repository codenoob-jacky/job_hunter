"""
Pinecone数据去重脚本 - 删除重复URL的职位数据
"""

from pinecone import Pinecone
import random
from collections import defaultdict

def deduplicate_pinecone():
    """去重Pinecone中的数据"""
    
    # 连接Pinecone
    pc = Pinecone(api_key="pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx")
    index = pc.Index("job-search")
    
    print("开始Pinecone数据去重...")
    
    # 获取当前数据量
    stats = index.describe_index_stats()
    total_count = stats.get('total_vector_count', 0)
    print(f"当前数据量: {total_count} 条")
    
    # 获取所有数据
    all_vectors = []
    dummy_vector = [random.random() for _ in range(1536)]
    
    print("正在获取所有数据...")
    for offset in range(0, total_count, 100):
        try:
            results = index.query(
                vector=dummy_vector,
                top_k=100,
                include_metadata=True,
                offset=offset
            )
            
            if not results['matches']:
                break
                
            all_vectors.extend(results['matches'])
            print(f"已获取 {len(all_vectors)} 条数据...")
            
        except Exception as e:
            print(f"获取数据失败: {e}")
            break
    
    print(f"总共获取 {len(all_vectors)} 条数据")
    
    # 按URL分组，找出重复数据
    url_groups = defaultdict(list)
    no_url_count = 0
    
    for vector in all_vectors:
        url = vector['metadata'].get('url', '')
        if url and url != "":
            url_groups[url].append(vector)
        else:
            no_url_count += 1
    
    print(f"无URL数据: {no_url_count} 条")
    print(f"有URL数据: {len(url_groups)} 个唯一URL")
    
    # 找出重复的URL
    duplicate_urls = {url: vectors for url, vectors in url_groups.items() if len(vectors) > 1}
    
    if not duplicate_urls:
        print("✅ 没有发现重复数据")
        return
    
    print(f"发现 {len(duplicate_urls)} 个重复URL，涉及数据:")
    
    # 统计重复情况
    total_duplicates = 0
    ids_to_delete = []
    
    for url, vectors in duplicate_urls.items():
        duplicate_count = len(vectors) - 1  # 保留1个，删除其余
        total_duplicates += duplicate_count
        
        print(f"  URL: {url[:50]}... ({len(vectors)} 条重复)")
        
        # 保留第一个，删除其余
        for vector in vectors[1:]:
            ids_to_delete.append(vector['id'])
    
    print(f"\n需要删除 {len(ids_to_delete)} 条重复数据")
    
    # 确认删除
    confirm = input("确认删除重复数据? (y/N): ")
    if confirm.lower() != 'y':
        print("取消删除操作")
        return
    
    # 分批删除
    batch_size = 100
    deleted_count = 0
    
    for i in range(0, len(ids_to_delete), batch_size):
        batch = ids_to_delete[i:i+batch_size]
        
        try:
            index.delete(ids=batch)
            deleted_count += len(batch)
            print(f"已删除 {deleted_count}/{len(ids_to_delete)} 条数据")
            
        except Exception as e:
            print(f"删除失败: {e}")
            break
    
    # 验证结果
    print("\n等待索引更新...")
    import time
    time.sleep(5)
    
    final_stats = index.describe_index_stats()
    final_count = final_stats.get('total_vector_count', 0)
    
    print(f"\n去重完成:")
    print(f"原始数据: {total_count} 条")
    print(f"删除重复: {deleted_count} 条")
    print(f"最终数据: {final_count} 条")
    print(f"节省空间: {((total_count - final_count) / total_count * 100):.1f}%")

if __name__ == "__main__":
    deduplicate_pinecone()