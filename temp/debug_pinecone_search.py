"""
Pinecone 向量搜索调试脚本
检查为什么所有搜索结果的score都相同
"""

import os
from pinecone import Pinecone
import random

def debug_pinecone_search():
    """调试Pinecone中的向量搜索"""
    
    print("="*70)
    print("🔍 Pinecone 向量搜索调试")
    print("="*70 + "\n")
    
    # 从环境变量获取API密钥
    pinecone_api_key = os.getenv('PINECONE_API_KEY')
    if not pinecone_api_key:
        print("❌ 错误: 未设置 PINECONE_API_KEY 环境变量")
        return
    
    try:
        # 连接到Pinecone
        pc = Pinecone(api_key=pinecone_api_key)
        index = pc.Index("job-search")
        
        print("✅ 已连接到Pinecone索引: job-search\n")
        
        # 获取索引统计
        stats = index.describe_index_stats()
        print(f"📊 索引统计:")
        print(f"  总向量数: {stats['total_vector_count']}")
        print(f"  命名空间数: {len(stats['namespaces'])}\n")
        
        # 查询前10个向量的ID
        print("📋 查询前10个向量...\n")
        
        # 使用随机向量进行搜索（获取最相似的结果）
        random_vector = [random.random() for _ in range(1536)]
        
        results = index.query(
            vector=random_vector,
            top_k=20,
            include_metadata=True
        )
        
        print(f"🔍 搜索结果: {len(results['matches'])} 个\n")
        
        # 分析搜索结果
        scores = []
        for i, match in enumerate(results['matches'][:10]):
            score = match['score']
            job_id = match['id']
            metadata = match.get('metadata', {})
            title = metadata.get('title', 'N/A')
            company = metadata.get('company', 'N/A')
            
            scores.append(score)
            
            print(f"{i+1}. {title[:30]}")
            print(f"   公司: {company[:30]}")
            print(f"   Score: {score:.6f}")
            print()
        
        # 分析scores
        print("="*70)
        print("📊 Score 分析:")
        print("="*70)
        
        if scores:
            unique_scores = set(scores)
            print(f"总结果数: {len(scores)}")
            print(f"唯一的score数: {len(unique_scores)}")
            print(f"最高score: {max(scores):.6f}")
            print(f"最低score: {min(scores):.6f}")
            print(f"平均score: {sum(scores)/len(scores):.6f}")
            
            if len(unique_scores) == 1:
                print(f"\n❌ 问题: 所有score都相同 ({scores[0]:.6f})!")
                print(f"   这表示所有向量都相同或者向量搜索不正常")
            elif len(unique_scores) < len(scores) / 2:
                print(f"\n⚠️  警告: score重复率很高 ({len(unique_scores)}/{len(scores)})")
                print(f"   这可能表示向量相似度太高")
            else:
                print(f"\n✅ Score分布正常，没有发现明显问题")
        
        # 获取两个不同的向量进行对比
        print("\n" + "="*70)
        print("🔬 向量相似度对比")
        print("="*70 + "\n")
        
        if len(results['matches']) >= 2:
            # 获取第1个和第2个向量
            match1 = results['matches'][0]
            match2 = results['matches'][1]
            
            print(f"向量1: {match1['id']}")
            print(f"  标题: {match1.get('metadata', {}).get('title', 'N/A')[:50]}")
            print(f"  相似度score: {match1['score']:.6f}")
            print()
            
            print(f"向量2: {match2['id']}")
            print(f"  标题: {match2.get('metadata', {}).get('title', 'N/A')[:50]}")
            print(f"  相似度score: {match2['score']:.6f}")
            print()
            
            score_diff = abs(match1['score'] - match2['score'])
            print(f"Score差异: {score_diff:.6f}")
            
            if score_diff < 0.0001:
                print("❌ 两个向量的score几乎相同！")
                print("   可能原因：所有向量都相同")
            else:
                print("✅ Score有明显差异")
        
        # 诊断建议
        print("\n" + "="*70)
        print("💡 诊断建议")
        print("="*70 + "\n")
        
        if len(unique_scores) == 1 if scores else False:
            print("❌ 所有向量似乎都相同")
            print()
            print("可能原因:")
            print("1. DashScope API 返回了相同的向量")
            print("2. 用于生成向量的文本都相同")
            print("3. 向量生成时出错，使用了fallback向量")
            print()
            print("解决方案:")
            print("1. 检查 _save_to_pinecone() 中的文本生成")
            print("2. 检查 _generate_embedding() 是否正确调用API")
            print("3. 检查DashScope API密钥是否正确")
            print("4. 查看爬虫日志中是否有API错误")
        else:
            print("✅ 向量似乎不相同")
            print("   Score分布正常")
        
    except Exception as e:
        print(f"❌ 错误: {e}")
        print()
        print("可能的原因:")
        print("1. Pinecone API密钥无效或过期")
        print("2. 索引不存在或已删除")
        print("3. 网络连接问题")

def check_specific_vectors():
    """检查特定向量的内容"""
    
    print("\n" + "="*70)
    print("🔍 检查特定向量的元数据")
    print("="*70 + "\n")
    
    pinecone_api_key = os.getenv('PINECONE_API_KEY')
    if not pinecone_api_key:
        return
    
    try:
        pc = Pinecone(api_key=pinecone_api_key)
        index = pc.Index("job-search")
        
        # 获取一些向量
        results = index.query(
            vector=[random.random() for _ in range(1536)],
            top_k=5,
            include_metadata=True
        )
        
        print("前5个向量的元数据:")
        print("-" * 70)
        
        for i, match in enumerate(results['matches']):
            metadata = match.get('metadata', {})
            print(f"\n{i+1}. {metadata.get('title', 'N/A')}")
            print(f"   公司: {metadata.get('company', 'N/A')}")
            print(f"   薪资: {metadata.get('salary', 'N/A')}")
            print(f"   来源: {metadata.get('source', 'N/A')}")
            print(f"   描述: {metadata.get('description', 'N/A')[:50]}")
            print(f"   URL: {metadata.get('url', 'N/A')[:50]}")
        
    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == "__main__":
    debug_pinecone_search()
    # check_specific_vectors()  # 需要Pinecone连接
