"""
数据修复工具 - 检查和修复Pinecone数据丢失问题
"""

import os
from pinecone import Pinecone
from datetime import datetime, timedelta

def check_pinecone_data():
    """检查Pinecone数据状态"""
    
    # 连接Pinecone
    pc = Pinecone(api_key="pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx")
    index = pc.Index("job-search")
    
    print("=" * 60)
    print("Pinecone数据检查报告")
    print("=" * 60)
    
    try:
        # 获取索引统计
        stats = index.describe_index_stats()
        total_vectors = stats.get('total_vector_count', 0)
        
        print(f"总向量数: {total_vectors}")
        print(f"索引维度: {stats.get('dimension', 'Unknown')}")
        print(f"索引状态: {stats.get('index_fullness', 'Unknown')}")
        
        # 检查最近的数据
        print(f"\n检查最近数据...")
        
        # 随机查询一些数据
        query_vector = [0.1] * 1536  # 测试向量
        results = index.query(
            vector=query_vector,
            top_k=10,
            include_metadata=True
        )
        
        if results['matches']:
            print(f"成功查询到 {len(results['matches'])} 条数据")
            
            # 分析数据时间分布
            crawl_times = []
            for match in results['matches']:
                crawled_at = match['metadata'].get('crawled_at', '')
                if crawled_at:
                    crawl_times.append(crawled_at)
            
            if crawl_times:
                print(f"最新数据时间: {max(crawl_times)}")
                print(f"最旧数据时间: {min(crawl_times)}")
            
            # 显示样本数据
            print(f"\n样本数据:")
            for i, match in enumerate(results['matches'][:3], 1):
                metadata = match['metadata']
                print(f"  {i}. {metadata.get('title', 'N/A')} @ {metadata.get('company', 'N/A')}")
                print(f"     时间: {metadata.get('crawled_at', 'N/A')}")
        else:
            print("未查询到任何数据")
        
        # 检查重复数据
        print(f"\n检查数据质量...")
        
        # 按公司统计
        company_query = index.query(
            vector=query_vector,
            top_k=50,
            include_metadata=True
        )
        
        companies = {}
        titles = {}
        
        for match in company_query['matches']:
            metadata = match['metadata']
            company = metadata.get('company', 'Unknown')
            title = metadata.get('title', 'Unknown')
            
            companies[company] = companies.get(company, 0) + 1
            titles[title] = titles.get(title, 0) + 1
        
        print(f"公司分布 (Top 5):")
        for company, count in sorted(companies.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  - {company}: {count} 个职位")
        
        print(f"\n职位分布 (Top 5):")
        for title, count in sorted(titles.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  - {title}: {count} 个职位")
        
        # 数据完整性建议
        print(f"\n数据分析:")
        if total_vectors < 300:
            print("数据量偏少，建议增加爬取频率")
        elif total_vectors > 1000:
            print("数据量充足")
        else:
            print("数据量适中")
        
        # 检查是否有重复过多的数据
        max_duplicate = max(titles.values()) if titles else 0
        if max_duplicate > 10:
            print(f"发现重复职位过多: 最多 {max_duplicate} 个相同职位")
            print("   建议优化去重逻辑")
        
    except Exception as e:
        print(f"检查失败: {e}")
    
    print("\n" + "=" * 60)

def clean_duplicate_data():
    """清理重复数据"""
    print("🧹 开始清理重复数据...")
    
    # 这里可以添加清理逻辑
    # 注意：Pinecone的删除操作需要谨慎
    
    print("⚠️  清理功能需要手动确认，请联系管理员")

if __name__ == "__main__":
    check_pinecone_data()
    
    # 可选：清理重复数据
    # clean_duplicate_data()