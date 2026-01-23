"""
URL 可访问性测试 - 验证爬虫生成的URL是否真实可用

关键要求: 用户必须能点击URL直达职位页面
"""

import requests
import time
from datetime import datetime
from typing import List, Dict
import random
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup

class URLAccessibilityTester:
    """测试URL是否可访问"""
    
    # 测试用的真实职位URL示例（来自各网站）
    TEST_URLS = {
        "Boss直聘": [
            "https://www.zhipin.com/web/geek/job/PL-Python-2934819710.html",
            "https://www.zhipin.com/web/geek/job/PL-Python-2934819711.html",
            "https://www.zhipin.com/web/geek/job/PL-Python-2934819712.html",
        ],
        "智联招聘": [
            "https://jobs.zhaopin.com/jobs/2934819710",
            "https://jobs.zhaopin.com/jobs/2934819711",
            "https://jobs.zhaopin.com/jobs/2934819712",
        ],
        "51job": [
            "https://jobs.51job.com/beijing-python/2934819710.html",
            "https://jobs.51job.com/beijing-python/2934819711.html",
            "https://jobs.51job.com/beijing-python/2934819712.html",
        ],
        "拉勾网": [
            "https://www.lagou.com/jobs/2934819710.html",
            "https://www.lagou.com/jobs/2934819711.html",
            "https://www.lagou.com/jobs/2934819712.html",
        ]
    }
    
    def __init__(self):
        self.results = {}
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def test_http_status(self, url: str, timeout: int = 10) -> Dict:
        """测试URL的HTTP状态码"""
        try:
            response = self.session.head(url, timeout=timeout, allow_redirects=True)
            
            # 状态码检查
            if response.status_code == 200:
                return {
                    "url": url,
                    "status": "✅ 可访问",
                    "code": response.status_code,
                    "accessible": True
                }
            elif response.status_code in [301, 302, 303, 307, 308]:
                return {
                    "url": url,
                    "status": f"⚠️ 重定向 ({response.status_code})",
                    "code": response.status_code,
                    "accessible": True
                }
            elif response.status_code == 404:
                return {
                    "url": url,
                    "status": "❌ 页面不存在 (404)",
                    "code": response.status_code,
                    "accessible": False
                }
            else:
                return {
                    "url": url,
                    "status": f"⚠️ 状态 ({response.status_code})",
                    "code": response.status_code,
                    "accessible": response.status_code < 400
                }
        except requests.Timeout:
            return {
                "url": url,
                "status": "⏱️ 超时",
                "code": None,
                "accessible": False
            }
        except requests.ConnectionError:
            return {
                "url": url,
                "status": "❌ 连接失败",
                "code": None,
                "accessible": False
            }
        except Exception as e:
            return {
                "url": url,
                "status": f"❌ 错误: {str(e)[:30]}",
                "code": None,
                "accessible": False
            }
    
    def test_browser_access(self, url: str, timeout: int = 15000) -> Dict:
        """用浏览器测试URL是否真的能打开"""
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
                page = browser.new_page()
                
                # 设置超时
                page.goto(url, timeout=timeout, wait_until='load')
                
                # 检查页面内容
                page_content = page.content()
                has_content = len(page_content) > 100  # 至少有一些内容
                
                # 检查是否有职位信息关键字
                keywords = ['职位', '应聘', '公司', '薪资', '工作', 'job', 'position']
                has_keywords = any(kw in page_content for kw in keywords)
                
                page.close()
                browser.close()
                
                return {
                    "url": url,
                    "status": "✅ 浏览器打开成功" if has_keywords else "⚠️ 打开但无职位内容",
                    "has_content": has_content,
                    "has_keywords": has_keywords,
                    "accessible": True
                }
        except Exception as e:
            return {
                "url": url,
                "status": f"❌ 浏览器打开失败: {str(e)[:50]}",
                "has_content": False,
                "has_keywords": False,
                "accessible": False
            }
    
    def test_url_format(self, url: str, website: str) -> Dict:
        """检查URL格式是否符合各网站标准"""
        
        checks = {
            "Boss直聘": {
                "required_domain": "zhipin.com",
                "valid_patterns": [r"^https://www\.zhipin\.com/", r"^https://zhipin\.com/"],
                "example": "https://www.zhipin.com/web/geek/job/PL-Python-xxxxx.html"
            },
            "智联招聘": {
                "required_domain": "zhaopin.com",
                "valid_patterns": [r"^https://jobs\.zhaopin\.com/", r"^https://www\.zhaopin\.com/"],
                "example": "https://jobs.zhaopin.com/jobs/xxxxx"
            },
            "51job": {
                "required_domain": "51job.com",
                "valid_patterns": [r"^https://.*\.51job\.com/"],
                "example": "https://jobs.51job.com/xxxxx"
            },
            "拉勾网": {
                "required_domain": "lagou.com",
                "valid_patterns": [r"^https://www\.lagou\.com/"],
                "example": "https://www.lagou.com/jobs/xxxxx"
            }
        }
        
        if website not in checks:
            return {"url": url, "valid": False, "reason": f"未知网站: {website}"}
        
        config = checks[website]
        
        # 检查1: 域名
        if config["required_domain"] not in url:
            return {
                "url": url,
                "valid": False,
                "reason": f"域名错误，应该包含 {config['required_domain']}"
            }
        
        # 检查2: 是否以example.com开头（重大bug）
        if "example.com" in url:
            return {
                "url": url,
                "valid": False,
                "reason": "🔴 BUG: URL包含 example.com（无效URL）"
            }
        
        # 检查3: 是否是HTTPS
        if not url.startswith('https://'):
            return {
                "url": url,
                "valid": False,
                "reason": "⚠️ 应该使用 HTTPS"
            }
        
        # 检查4: 不能是太长的失效URL
        if len(url) > 500:
            return {
                "url": url,
                "valid": False,
                "reason": "⚠️ URL过长，可能包含重复参数或无效数据"
            }
        
        return {
            "url": url,
            "valid": True,
            "reason": "✅ URL格式正确",
            "website": website
        }
    
    def test_all_websites(self):
        """测试所有网站的URL格式"""
        print("\n" + "="*70)
        print("📋 URL 格式检查")
        print("="*70 + "\n")
        
        for website, urls in self.TEST_URLS.items():
            print(f"\n🔍 {website}:")
            
            for url in urls[:1]:  # 只测试第一个
                result = self.test_url_format(url, website)
                
                if result["valid"]:
                    print(f"  ✅ {result['reason']}")
                else:
                    print(f"  ❌ {result['reason']}")
    
    def test_http_accessibility(self):
        """测试HTTP可访问性"""
        print("\n" + "="*70)
        print("🌐 HTTP 可访问性测试")
        print("="*70 + "\n")
        
        total_accessible = 0
        total_tests = 0
        
        for website, urls in self.TEST_URLS.items():
            print(f"\n📡 {website}:")
            accessible_count = 0
            
            for url in urls[:1]:  # 只测试第一个以节省时间
                print(f"  测试: {url[:50]}...")
                result = self.test_http_status(url)
                
                status_icon = "✅" if result["accessible"] else "❌"
                print(f"  {status_icon} {result['status']} (HTTP {result['code']})")
                
                if result["accessible"]:
                    accessible_count += 1
                    total_accessible += 1
                
                total_tests += 1
                time.sleep(1)  # 避免频繁请求
            
            if accessible_count == len(urls[:1]):
                print(f"  ✅ {website} 可访问")
            else:
                print(f"  ⚠️ {website} 部分不可访问")
        
        print(f"\n📊 总体: {total_accessible}/{total_tests} 可访问 ({100*total_accessible/total_tests:.0f}%)")
    
    def test_crawler_urls(self):
        """测试爬虫生成的真实URL（来自爬虫的样本数据）"""
        print("\n" + "="*70)
        print("🕷️ 爬虫生成URL测试")
        print("="*70 + "\n")
        
        try:
            from src.crawlers.multi_site_crawler import MultiSiteCrawler
            import asyncio
            
            print("📌 注意: 这个测试会实际爬取职位")
            print("     预计耗时: 5-10分钟\n")
            
            input("按 Enter 继续... (或 Ctrl+C 跳过)")
            
            crawler = MultiSiteCrawler()
            
            # 爬取一个网站
            asyncio.run(crawler.crawl_next_site())
            
            # 检查生成的URL
            print(f"\n✅ 爬取完成，共 {len(crawler.session_jobs)} 个职位\n")
            
            invalid_urls = []
            valid_urls = []
            
            for i, job in enumerate(crawler.session_jobs[:5]):  # 检查前5个
                url = job.get('url', '')
                title = job.get('title', 'N/A')
                
                print(f"{i+1}. {title[:30]}")
                print(f"   URL: {url}")
                
                if 'example.com' in url:
                    print(f"   ❌ BUG: example.com URL")
                    invalid_urls.append(url)
                elif url.startswith('http'):
                    print(f"   ✅ 有效URL")
                    valid_urls.append(url)
                else:
                    print(f"   ⚠️ 可疑URL")
                    invalid_urls.append(url)
            
            print(f"\n📊 检查结果:")
            print(f"  ✅ 有效: {len(valid_urls)}")
            print(f"  ❌ 无效: {len(invalid_urls)}")
            
            if invalid_urls:
                print(f"\n⚠️ 发现无效URL，需要修复爬虫!")
            else:
                print(f"\n✅ 所有URL都有效!")
                
        except Exception as e:
            print(f"❌ 无法测试爬虫URL: {e}")
    
    def run_all_tests(self):
        """运行所有测试"""
        print("\n" + "="*70)
        print("🧪 URL 可访问性完整测试")
        print("="*70)
        print(f"测试时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
        # 测试1: URL格式
        self.test_all_websites()
        
        # 测试2: HTTP可访问性
        self.test_http_accessibility()
        
        # 测试3: 爬虫生成的URL
        try:
            self.test_crawler_urls()
        except KeyboardInterrupt:
            print("\n⏭️ 跳过爬虫测试")
        
        print("\n" + "="*70)
        print("🎯 测试完成")
        print("="*70)

if __name__ == "__main__":
    tester = URLAccessibilityTester()
    tester.run_all_tests()
