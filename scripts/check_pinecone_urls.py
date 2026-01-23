"""
检查Pinecone中的URL数据 - 调试去重问题
"""

from pinecone import Pinecone
import random
from collections import Counter

def check_pinecone_urls():
    """检查Pinecone中的URL数据"""
    
    # 连接Pinecone
    pc = Pinecone(api_key="pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx")
    index = pc.Index("job-search")
    
    print("检查Pinecone中的URL数据...")
    
    # 获取样本数据
    dummy_vector = [random.random() for _ in range(1536)]
    results = index.query(
        vector=dummy_vector,
        top_k=20,  # 只取20条样本
        include_metadata=True
    )
    
    print(f"获取到 {len(results['matches'])} 条样本数据")
    print("\n样本URL分析:")
    print("=" * 60)
    
    urls = []
    for i, match in enumerate(results['matches'], 1):
        metadata = match['metadata']
        url = metadata.get('url', '')
        title = metadata.get('title', 'Unknown')
        company = metadata.get('company', 'Unknown')
        
        print(f"{i}. {title} @ {company}")
        print(f"   URL: {url}")
        print(f"   URL长度: {len(url)}")
        print(f"   URL类型: {type(url)}")
        print()
        
        urls.append(url)
    
    # 统计URL情况
    print("URL统计:")
    print("=" * 60)
    
    # 空URL统计
    empty_urls = sum(1 for url in urls if not url or url == "")
    print(f"空URL数量: {empty_urls}/{len(urls)}")
    
    # URL重复统计
    url_counts = Counter(urls)
    duplicates = {url: count for url, count in url_counts.items() if count > 1}
    
    if duplicates:
        print(f"发现重复URL: {len(duplicates)} 个")
        for url, count in duplicates.items():
            print(f"  {url[:50]}... (重复 {count} 次)")
    else:
        print("样本中无重复URL")
    
    # URL格式分析
    print(f"\nURL格式分析:")
    unique_urls = set(urls)
    for url in list(unique_urls)[:5]:
        if url:
            print(f"  示例: {url}")
    
    return urls

if __name__ == "__main__":
    check_pinecone_urls()