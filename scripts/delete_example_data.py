"""
删除Pinecone中所有example.com的测试数据
"""

from pinecone import Pinecone
import random

def delete_example_data():
    """删除所有example.com的数据"""
    
    # 连接Pinecone
    pc = Pinecone(api_key="pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx")
    index = pc.Index("job-search")
    
    print("开始清理example.com测试数据...")
    
    # 获取当前数据量
    stats = index.describe_index_stats()
    total_count = stats.get('total_vector_count', 0)
    print(f"当前数据量: {total_count} 条")
    
    # 获取所有数据
    all_vectors = []
    seen_ids_in_loop = set() # 新增：在循环中实时记录ID
    dummy_vector = [random.random() for _ in range(1536)]
    
    print(f"目标获取数量: {total_count} 条")

    # 多次查询获取所有数据
    for i in range(10):  # 最多查询10次
        print(f"正在进行第 {i+1} 次扫描...")
        results = index.query(
            vector=dummy_vector,
            top_k=1000,
            include_metadata=True
        )
        
        if not results['matches']:
            break
            
        # 实时去重并添加到列表
        batch_new_count = 0
        for match in results['matches']:
            if match['id'] not in seen_ids_in_loop:
                seen_ids_in_loop.add(match['id'])
                all_vectors.append(match)
                batch_new_count += 1
        
        print(f"  - 本次命中: {len(results['matches'])} 条")
        print(f"  - 新增唯一数据: {batch_new_count} 条")
        print(f"  - 当前总收集: {len(seen_ids_in_loop)}/{total_count}")

        # 核心修改：如果收集到的唯一ID数量 >= 数据库总量，就直接停止
        if len(seen_ids_in_loop) >= total_count:
            print("✅ 已获取库中所有数据，提前结束扫描。")
            break
        
        # 即使没满，如果某次返回少于1000，也说明到底了
        if len(results['matches']) < 1000:
            break
            
        dummy_vector = [random.random() for _ in range(1536)]
    
    print(f"总共获取: {len(all_vectors)} 条数据")
    
    # 去重（因为可能有重复查询）
    seen_ids = set()
    unique_vectors = []
    for vector in all_vectors:
        if vector['id'] not in seen_ids:
            seen_ids.add(vector['id'])
            unique_vectors.append(vector)
    
    print(f"去重后: {len(unique_vectors)} 条数据")
    
    # 找出example.com的数据
    example_ids = []
    for vector in unique_vectors:
        url = vector['metadata'].get('url', '')
        if 'example.com' in url:
            example_ids.append(vector['id'])
            title = vector['metadata'].get('title', 'Unknown')
            print(f"  找到测试数据: {title[:30]}...")
    
    # 直接删除，不等待确认
    if not example_ids:
        print("✅ 没有找到测试数据")
        return
    
    print(f"\n找到 {len(example_ids)} 条example.com测试数据，开始删除...")
    
    # 分批删除
    batch_size = 100
    deleted_count = 0
    
    for i in range(0, len(example_ids), batch_size):
        batch = example_ids[i:i+batch_size]
        
        try:
            index.delete(ids=batch)
            deleted_count += len(batch)
            print(f"已删除 {deleted_count}/{len(example_ids)} 条测试数据")
            
        except Exception as e:
            print(f"删除失败: {e}")
            break
    
    # 验证结果
    print("\n等待索引更新...")
    import time
    time.sleep(10)  # 增加等待时间
    
    final_stats = index.describe_index_stats()
    final_count = final_stats.get('total_vector_count', 0)
    
    print(f"\n清理完成:")
    print(f"原始数据: {total_count} 条")
    print(f"删除测试数据: {deleted_count} 条")
    print(f"剩余真实数据: {final_count} 条")
    if total_count > 0:
        print(f"清理率: {(deleted_count / total_count * 100):.1f}%")

if __name__ == "__main__":
    delete_example_data()