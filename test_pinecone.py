"""
测试Pinecone连接和数据存储
"""

try:
    from pinecone import Pinecone
    print("Pinecone库导入成功")
except ImportError:
    print("Pinecone库未安装")
    exit()

# 测试连接
try:
    pc = Pinecone(api_key='pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx')
    print("Pinecone连接成功")
    
    # 列出索引
    indexes = pc.list_indexes()
    print(f"可用索引: {indexes.names()}")
    
    # 检查job-search索引
    if 'job-search' in indexes.names():
        index = pc.Index('job-search')
        stats = index.describe_index_stats()
        print(f"job-search索引统计: {stats}")
        
        # 测试查询
        try:
            results = index.query(
                vector=[0.1] * 1536,  # 测试向量
                top_k=1,
                include_metadata=True
            )
            print(f"查询结果: {len(results['matches'])} 个匹配")
        except Exception as e:
            print(f"查询失败: {e}")
    else:
        print("job-search索引不存在")
        
except Exception as e:
    print(f"Pinecone连接失败: {e}")
    print("请检查API Key是否正确")