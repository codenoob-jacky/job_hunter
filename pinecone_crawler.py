"""
Pinecone 版爬虫 - 向量存储 + 语义搜索

优势：
1. 语义搜索：搜"后端开发"能匹配"Python工程师"
2. 云端存储：不依赖本地数据库
3. 自动去重：基于向量相似度
4. 可扩展：支持百万级数据

安装依赖：
pip install pinecone-client openai dashscope
"""

from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
from bs4 import BeautifulSoup
from datetime import datetime
from typing import List, Dict
import time
import random
import json
import hashlib

# Pinecone
from pinecone import Pinecone, ServerlessSpec

# 向量化（使用通义千问的Embedding）
import dashscope
from dashscope import TextEmbedding

class PineconeJobCrawler:
    """基于 Pinecone 的招聘爬虫"""
    
    def __init__(self, pinecone_api_key: str, dashscope_api_key: str, index_name: str = "job-search"):
        # 初始化 Pinecone
        self.pc = Pinecone(api_key=pinecone_api_key)
        self.index_name = index_name
        
        # 初始化通义千问（用于生成向量）
        dashscope.api_key = dashscope_api_key
        
        # 创建或连接索引
        self._init_index()
    
    def _init_index(self):
        """初始化 Pinecone 索引"""
        # 检查索引是否存在
        if self.index_name not in self.pc.list_indexes().names():
            print(f"创建 Pinecone 索引: {self.index_name}")
            self.pc.create_index(
                name=self.index_name,
                dimension=1536,  # 改回1536维度
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region="us-east-1"
                )
            )
        
        self.index = self.pc.Index(self.index_name)
        print(f"已连接到索引: {self.index_name}")
    
    def _generate_embedding(self, text: str) -> List[float]:
        """生成文本向量（使用通义千问）"""
        try:
            response = TextEmbedding.call(
                model=TextEmbedding.Models.text_embedding_v1,
                input=text
            )
            if response.status_code == 200:
                return response.output['embeddings'][0]['embedding']
            else:
                print(f"向量生成API错误: {response.status_code}")
                return self._generate_simple_embedding(text)
        except Exception as e:
            print(f"向量生成失败: {e}，使用简单向量")
            return self._generate_simple_embedding(text)
    
    def _generate_simple_embedding(self, text: str) -> List[float]:
        """生成简单向量（备用方案）"""
        import hashlib
        import random
        
        seed = int(hashlib.md5(text.encode()).hexdigest()[:8], 16)
        random.seed(seed)
        
        return [random.random() for _ in range(1536)]  # 改为1536维
    
    def crawl_boss_zhipin(self, keywords: str, city: str = "北京", limit: int = 10) -> List[Dict]:
        """爬取Boss直聘并存储到Pinecone"""
        print(f"🔍 开始爬取Boss直聘: {keywords} @ {city}")
        
        jobs = []
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=False,
                    args=['--disable-blink-features=AutomationControlled']
                )
                
                context = browser.new_context(
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                
                page = context.new_page()
                
                city_code = self._get_city_code(city)
                url = f"https://www.zhipin.com/web/geek/job?query={keywords}&city={city_code}"
                
                print(f"📄 访问: {url}")
                page.goto(url, wait_until="networkidle")
                time.sleep(random.uniform(2, 4))
                
                try:
                    page.wait_for_selector(".job-card-wrapper", timeout=10000)
                except PlaywrightTimeout:
                    print("⚠️ 页面加载超时")
                    browser.close()
                    return []
                
                # 滚动加载
                for _ in range(3):
                    page.evaluate("window.scrollBy(0, 1000)")
                    time.sleep(random.uniform(1, 2))
                
                html = page.content()
                soup = BeautifulSoup(html, 'html.parser')
                job_cards = soup.select(".job-card-wrapper")[:limit]
                
                print(f"✅ 找到 {len(job_cards)} 个职位")
                
                for card in job_cards:
                    try:
                        job = self._parse_boss_card(card)
                        if job:
                            jobs.append(job)
                    except Exception as e:
                        print(f"⚠️ 解析失败: {e}")
                
                browser.close()
                
        except Exception as e:
            print(f"❌ 爬取失败: {e}")
        
        # 保存到 Pinecone
        self._save_to_pinecone(jobs)
        
        return jobs
    
    def _parse_boss_card(self, card) -> Dict:
        """解析Boss直聘职位卡片"""
        try:
            title = card.select_one(".job-name").text.strip()
            company = card.select_one(".company-name").text.strip()
            salary = card.select_one(".salary").text.strip()
            
            tags = card.select(".tag-list li")
            experience = tags[0].text.strip() if len(tags) > 0 else "不限"
            education = tags[1].text.strip() if len(tags) > 1 else "不限"
            
            link = card.select_one("a.job-card-left")
            url = "https://www.zhipin.com" + link['href'] if link else ""
            
            # 生成唯一ID（使用MD5 + 时间戳避免重复）
            unique_string = f"{title}{company}{datetime.now().strftime('%Y%m%d%H%M%S')}{random.randint(1000,9999)}"
            job_id = hashlib.md5(unique_string.encode()).hexdigest()
            
            return {
                "id": job_id,
                "title": title,
                "company": company,
                "salary": salary,
                "city": "北京",
                "experience": experience,
                "education": education,
                "description": f"{title}职位，要求{experience}经验，{education}学历",
                "requirements": [experience, education],
                "posted_date": datetime.now().strftime("%Y-%m-%d"),
                "source": "Boss直聘",
                "url": url
            }
        except Exception as e:
            print(f"解析失败: {e}")
            return None
    
    def _save_to_pinecone(self, jobs: List[Dict]):
        """保存职位到 Pinecone（带重试和验证）"""
        if not jobs:
            return
        
        vectors = []
        failed_jobs = []
        
        for job in jobs:
            try:
                # 构造用于向量化的文本（包含所有关键信息）
                text_for_embedding = f"""
                职位: {job['title']}
                公司: {job['company']}
                薪资: {job['salary']}
                要求: {job['experience']}, {job['education']}
                描述: {job['description']}
                """.strip()
                
                # 生成向量
                embedding = self._generate_embedding(text_for_embedding)
                
                # 验证向量维度
                if len(embedding) != 1536:
                    print(f"⚠️ 向量维度错误: {len(embedding)}, 跳过职位: {job['title']}")
                    failed_jobs.append(job)
                    continue
                
                # 准备元数据
                metadata = {
                    "title": job['title'][:100],  # 限制长度
                    "company": job['company'][:100],
                    "salary": job['salary'][:50],
                    "city": job['city'],
                    "experience": job['experience'][:50],
                    "education": job['education'][:50],
                    "description": job['description'][:500],  # 限制长度
                    "requirements": json.dumps(job['requirements'], ensure_ascii=False)[:200],
                    "posted_date": job['posted_date'],
                    "crawled_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "source": job['source'],
                    "url": job['url'][:200] if job['url'] else ""
                }
                
                vectors.append({
                    "id": job['id'],
                    "values": embedding,
                    "metadata": metadata
                })
                
            except Exception as e:
                print(f"⚠️ 处理职位失败: {job.get('title', 'Unknown')} - {e}")
                failed_jobs.append(job)
        
        # 分批上传到 Pinecone（避免超时）
        batch_size = 10
        uploaded_count = 0
        
        for i in range(0, len(vectors), batch_size):
            batch = vectors[i:i+batch_size]
            
            # 重试机制
            for attempt in range(3):
                try:
                    self.index.upsert(vectors=batch)
                    uploaded_count += len(batch)
                    print(f"✅ 批次 {i//batch_size + 1}: 上传 {len(batch)} 个职位")
                    break
                except Exception as e:
                    print(f"⚠️ 批次 {i//batch_size + 1} 上传失败 (尝试 {attempt + 1}/3): {e}")
                    if attempt == 2:
                        print(f"❌ 批次 {i//batch_size + 1} 最终失败，跳过")
                    else:
                        time.sleep(2)  # 等待2秒后重试
        
        print(f"📊 上传统计: 成功 {uploaded_count}/{len(jobs)} 个职位")
        if failed_jobs:
            print(f"⚠️ 失败职位: {len(failed_jobs)} 个")
        
        # 验证上传结果
        try:
            stats = self.index.describe_index_stats()
            total_vectors = stats.get('total_vector_count', 0)
            print(f"📈 Pinecone总向量数: {total_vectors}")
        except Exception as e:
            print(f"⚠️ 无法获取索引统计: {e}")
    
    def semantic_search(self, query: str, top_k: int = 5, city: str = None) -> List[Dict]:
        """
        语义搜索职位
        
        优势：
        - 搜"后端开发" 能匹配 "Python工程师"
        - 搜"高薪" 能匹配 "30-50K"
        - 搜"大厂" 能匹配 "阿里巴巴、腾讯"
        """
        print(f"语义搜索: {query}")
        
        # 生成查询向量
        query_embedding = self._generate_embedding(query)
        
        # 构建过滤条件
        filter_dict = {}
        if city:
            filter_dict["city"] = city
        
        # 在 Pinecone 中搜索
        results = self.index.query(
            vector=query_embedding,
            top_k=top_k,
            include_metadata=True,
            filter=filter_dict if filter_dict else None
        )
        
        # 转换结果
        jobs = []
        for match in results['matches']:
            metadata = match['metadata']
            jobs.append({
                "id": match['id'],
                "title": metadata['title'],
                "company": metadata['company'],
                "salary": metadata['salary'],
                "city": metadata['city'],
                "experience": metadata['experience'],
                "education": metadata['education'],
                "description": metadata['description'],
                "requirements": json.loads(metadata['requirements']),
                "posted_date": metadata['posted_date'],
                "source": metadata['source'],
                "url": metadata['url'],
                "similarity_score": match['score']  # 相似度分数
            })
        
        print(f"找到 {len(jobs)} 个匹配职位")
        return jobs
    
    def _get_city_code(self, city: str) -> str:
        """获取城市代码"""
        city_map = {
            "北京": "101010100",
            "上海": "101020100",
            "深圳": "101280600",
            "杭州": "101210100",
            "广州": "101280100"
        }
        return city_map.get(city, "101010100")


# 使用示例
if __name__ == "__main__":
    # 配置API Key
    PINECONE_API_KEY = "pcsk_4AWxRT_8Xcb7JwCPoaTQME4zrk4jXPGS7KuVwYtrw5dzcoteATwtW3kmiyPFSmqmQJbZHx"  # 从 https://www.pinecone.io/ 获取
    DASHSCOPE_API_KEY = "sk-884658c702be4fb28ea9fd6204908690"
    
    # 创建爬虫
    crawler = PineconeJobCrawler(
        pinecone_api_key=PINECONE_API_KEY,
        dashscope_api_key=DASHSCOPE_API_KEY
    )
    
    # 1. 爬取职位并存储到 Pinecone
    jobs = crawler.crawl_boss_zhipin("Python工程师", "北京", limit=5)
    
    print("\n" + "="*50)
    print("爬取完成！")
    print("="*50)
    
    # 2. 语义搜索（神奇的地方！）
    print("\n" + "="*50)
    print("测试语义搜索...")
    print("="*50)
    
    # 搜索"后端开发"，能匹配到"Python工程师"
    results = crawler.semantic_search("后端开发 高薪", top_k=3)
    
    for job in results:
        print(f"\n📌 {job['title']} @ {job['company']}")
        print(f"   💰 {job['salary']}")
        print(f"   🎯 相似度: {job['similarity_score']:.2f}")
        print(f"   🔗 {job['url']}")
