"""
向量重复问题诊断脚本
检查：
1. 生成的嵌入文本是否真的不同
2. 向量生成是否正常
3. Pinecone中的向量是否真的相同
"""

import hashlib
import random
from datetime import datetime

def diagnose_embedding_issue():
    """诊断向量重复问题"""
    
    print("="*70)
    print("🔍 向量重复问题诊断")
    print("="*70 + "\n")
    
    # 模拟爬虫数据
    jobs = [
        {
            'title': 'Python开发工程师',
            'company': '字节跳动',
            'salary': '30k-50k',
            'experience': '3年以上',
            'education': '本科',
            'description': '招聘Python开发工程师',
            'source': 'Boss直聘',
        },
        {
            'title': 'Go后端工程师',
            'company': '阿里巴巴',
            'salary': '35k-55k',
            'experience': '5年以上',
            'education': '本科',
            'description': '招聘Go后端工程师',
            'source': '拉勾网',
        },
        {
            'title': '产品经理',
            'company': '腾讯',
            'salary': '25k-40k',
            'experience': '3年以上',
            'education': '本科',
            'description': '招聘产品经理',
            'source': '智联招聘',
        }
    ]
    
    print("📌 问题1: 检查用于嵌入的文本是否真的不同\n")
    
    for i, job in enumerate(jobs):
        text_for_embedding = f"""
        职位: {job['title']}
        公司: {job['company']}
        薪资: {job['salary']}
        要求: {job['experience']}, {job['education']}
        描述: {job['description']}
        """.strip()
        
        print(f"职位 {i+1}: {job['title']}")
        print(f"  嵌入文本长度: {len(text_for_embedding)}")
        print(f"  文本内容:\n    {text_for_embedding[:100]}...")
        print()
    
    # 问题2: 检查简单向量生成是否有差异
    print("\n📌 问题2: 检查向量生成是否产生不同向量\n")
    
    embeddings = []
    for i, job in enumerate(jobs):
        text_for_embedding = f"""
        职位: {job['title']}
        公司: {job['company']}
        薪资: {job['salary']}
        要求: {job['experience']}, {job['education']}
        描述: {job['description']}
        """.strip()
        
        # 使用简单向量生成（模拟_generate_simple_embedding）
        seed = int(hashlib.md5(text_for_embedding.encode()).hexdigest()[:8], 16)
        random.seed(seed)
        embedding = [random.random() for _ in range(1536)]
        
        embeddings.append(embedding)
        
        print(f"职位 {i+1}: {job['title']}")
        print(f"  前10个向量值: {embedding[:10]}")
        print(f"  向量哈希: {hashlib.md5(str(embedding).encode()).hexdigest()[:16]}")
        print()
    
    # 检查向量是否相同
    print("\n📌 问题3: 检查向量是否真的相同\n")
    
    all_same = True
    for i in range(len(embeddings)-1):
        if embeddings[i] == embeddings[i+1]:
            print(f"❌ 向量 {i+1} 和 {i+2} 相同!")
            all_same = False
        else:
            print(f"✅ 向量 {i+1} 和 {i+2} 不同")
    
    if all_same:
        print(f"\n✅ 所有向量都不同 - 向量生成正常")
    else:
        print(f"\n❌ 部分向量相同 - 存在问题!")
    
    # 问题4: 检查可能导致向量相同的原因
    print("\n\n📌 问题4: 可能导致向量相同的原因\n")
    
    print("原因分析：")
    print()
    
    print("❌ 原因1: 用于嵌入的文本相同或为空")
    print("  症状: 所有职位的嵌入文本都是通用的字符串")
    print("  检查: 确保每个职位都有不同的 title, company, salary等\n")
    
    print("❌ 原因2: 嵌入API返回错误，使用了通用的fallback向量")
    print("  症状: 所有向量都是相同的随机数组")
    print("  检查: 检查DashScope API是否正常工作\n")
    
    print("❌ 原因3: 数据库中的向量没有正确更新")
    print("  症状: Pinecone中显示所有向量相同")
    print("  检查: 确保每次上传到Pinecone时，向量确实不同\n")
    
    print("❌ 原因4: 职位数据本身重复")
    print("  症状: 爬虫爬到的所有职位数据都一样")
    print("  检查: 检查爬虫是否正确解析了职位信息\n")

def test_real_embedding_difference():
    """测试真实embedding是否产生不同向量"""
    
    print("\n" + "="*70)
    print("🧪 实际向量生成测试")
    print("="*70 + "\n")
    
    # 尝试调用真实的DashScope API
    try:
        import dashscope
        from dashscope import TextEmbedding
        
        dashscope.api_key = "your_api_key"  # 需要替换
        
        texts = [
            "Python 开发工程师 字节跳动 薪资30k-50k",
            "Go 后端工程师 阿里巴巴 薪资35k-55k",
            "产品经理 腾讯 薪资25k-40k"
        ]
        
        print("使用DashScope生成真实向量...\n")
        
        embeddings = []
        for text in texts:
            try:
                response = TextEmbedding.call(
                    model=TextEmbedding.Models.text_embedding_v1,
                    input=text
                )
                if response.status_code == 200:
                    embedding = response.output['embeddings'][0]['embedding']
                    embeddings.append(embedding)
                    print(f"✅ {text[:30]}")
                    print(f"   向量维度: {len(embedding)}")
                    print(f"   前5个值: {embedding[:5]}")
                    print()
            except Exception as e:
                print(f"❌ 生成向量失败: {e}")
        
        # 检查向量是否不同
        if len(embeddings) > 1:
            print("向量对比：")
            for i in range(len(embeddings)-1):
                # 计算向量相似度
                dot_product = sum(a*b for a,b in zip(embeddings[i], embeddings[i+1]))
                norm1 = sum(a*a for a in embeddings[i]) ** 0.5
                norm2 = sum(a*a for a in embeddings[i+1]) ** 0.5
                similarity = dot_product / (norm1 * norm2) if norm1 and norm2 else 0
                
                print(f"向量{i+1} vs 向量{i+2}: 相似度 = {similarity:.4f}")
                if similarity > 0.99:
                    print(f"  ⚠️ 向量太相似了!")
                else:
                    print(f"  ✅ 向量差异足够大")
    
    except Exception as e:
        print(f"❌ 无法测试真实API: {e}")
        print("   请确保已设置正确的API密钥\n")

def suggest_fixes():
    """提出修复建议"""
    
    print("\n" + "="*70)
    print("💡 修复建议")
    print("="*70 + "\n")
    
    print("修复1: 增强嵌入文本的多样性")
    print("-" * 70)
    print("当前: 职位/公司/薪资/要求/描述")
    print("建议: 职位/公司/薪资/要求/描述 + 城市 + 来源 + 职位等级 + 技能要求")
    print()
    print("""
    改进版本:
    text_for_embedding = f\"\"\"
    职位: {job['title']}
    公司: {job['company']}
    薪资: {job['salary']}
    工作地点: {job['city']}
    经验: {job['experience']}
    学历: {job['education']}
    职位描述: {job['description']}
    要求技能: {', '.join(job['requirements'])}
    招聘来源: {job['source']}
    职位ID: {job['id']}
    \"\"\".strip()
    """)
    
    print("\n修复2: 验证DashScope API")
    print("-" * 70)
    print("""
    添加日志验证：
    - 检查每个职位的嵌入文本是否真的不同
    - 检查API返回的向量维度是否正确
    - 检查是否有API调用失败的情况
    """)
    
    print("\n修复3: 添加向量多样性检查")
    print("-" * 70)
    print("""
    在上传前验证向量：
    - 计算向量的哈希值
    - 检查是否有重复的哈希值
    - 如果发现重复，输出警告并记录
    """)
    
    print("\n修复4: 调试Pinecone搜索结果")
    print("-" * 70)
    print("""
    添加搜索调试：
    - 随机选一个职位的向量
    - 用它在Pinecone中搜索
    - 观察返回的score是否都相同
    - 如果都相同，说明向量确实相同
    """)

if __name__ == "__main__":
    diagnose_embedding_issue()
    # test_real_embedding_difference()  # 需要API密钥
    suggest_fixes()
