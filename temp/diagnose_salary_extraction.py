"""
薪资提取诊断 - 分析各网站的薪资字段结构

这个脚本用来:
1. 抓取实际的职位卡片HTML
2. 分析薪资信息在哪个选择器中
3. 找到最准确的薪资提取方式
"""

import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import time

class SalaryExtractorDiagnostic:
    """薪资提取诊断工具"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def diagnose_boss_direct(self):
        """诊断Boss直聘的薪资选择器"""
        print("\n" + "="*70)
        print("🔍 Boss直聘 薪资字段诊断")
        print("="*70)
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto("https://www.zhipin.com/web/geek/job?query=Python&city=101010100", timeout=15000)
                time.sleep(3)
                
                html = page.content()
                soup = BeautifulSoup(html, 'html.parser')
                
                # 找第一个职位卡片
                cards = soup.select(".job-card-item, .job-item, [data-job-id]")
                
                if cards:
                    card = cards[0]
                    print(f"\n✅ 找到职位卡片")
                    
                    # 分析薪资字段
                    print("\n📊 薪资字段分析:")
                    
                    # 可能的选择器
                    selectors = [
                        ".salary",
                        ".red",
                        ".job-limit .red",
                        ".limit-box .red",
                        ".job-salary",
                        ".flex .red",
                        ".job-info .red",
                        ".salary-wrap",
                        "span.red",
                        "div.red",
                    ]
                    
                    found = False
                    for selector in selectors:
                        elem = card.select_one(selector)
                        if elem:
                            text = elem.text.strip()
                            if text and not text.startswith('应届'):
                                print(f"  ✓ {selector:30s} → {text}")
                                found = True
                    
                    if not found:
                        print(f"  ❌ 没找到薪资信息")
                        print(f"\n  完整卡片HTML:")
                        print(f"  {str(card)[:500]}...")
                else:
                    print(f"❌ 没找到职位卡片")
                
                browser.close()
                
        except Exception as e:
            print(f"❌ 诊断失败: {e}")
    
    def diagnose_zhilian(self):
        """诊断智联招聘的薪资选择器"""
        print("\n" + "="*70)
        print("🔍 智联招聘 薪资字段诊断")
        print("="*70)
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto("https://sou.zhaopin.com/jobs/searchresult.ashx?kw=Python&jl=101010100", timeout=15000)
                time.sleep(3)
                
                html = page.content()
                soup = BeautifulSoup(html, 'html.parser')
                
                # 找第一个职位卡片
                cards = soup.select(".newlist-box li, .job-item, .zp-item")
                
                if cards:
                    card = cards[0]
                    print(f"\n✅ 找到职位卡片")
                    
                    # 分析薪资字段
                    print("\n📊 薪资字段分析:")
                    
                    # 可能的选择器
                    selectors = [
                        ".salary",
                        ".gx-right",
                        ".gx",
                        ".salary-info",
                        ".job-salary",
                        ".salary-txt",
                        "p.salary",
                        "span.salary",
                    ]
                    
                    found = False
                    for selector in selectors:
                        elem = card.select_one(selector)
                        if elem:
                            text = elem.text.strip()
                            if text:
                                print(f"  ✓ {selector:30s} → {text}")
                                found = True
                    
                    if not found:
                        print(f"  ❌ 没找到薪资信息")
                        print(f"\n  完整卡片HTML:")
                        print(f"  {str(card)[:500]}...")
                else:
                    print(f"❌ 没找到职位卡片")
                
                browser.close()
                
        except Exception as e:
            print(f"❌ 诊断失败: {e}")
    
    def diagnose_51job(self):
        """诊断51job的薪资选择器"""
        print("\n" + "="*70)
        print("🔍 51job 薪资字段诊断")
        print("="*70)
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto("https://search.51job.com/list/010000,000000,0000,00,9,99,python,2,1.html", timeout=15000)
                time.sleep(3)
                
                html = page.content()
                soup = BeautifulSoup(html, 'html.parser')
                
                # 找第一个职位卡片
                cards = soup.select(".j_joblist, .joblist li, .job-item")
                
                if cards:
                    card = cards[0]
                    print(f"\n✅ 找到职位卡片")
                    
                    # 分析薪资字段
                    print("\n📊 薪资字段分析:")
                    
                    # 可能的选择器
                    selectors = [
                        ".salary",
                        ".t4",
                        ".job-salary",
                        ".t3",
                        "span.txt-tips",
                        ".t-tips",
                    ]
                    
                    found = False
                    for selector in selectors:
                        elem = card.select_one(selector)
                        if elem:
                            text = elem.text.strip()
                            if text:
                                print(f"  ✓ {selector:30s} → {text}")
                                found = True
                    
                    if not found:
                        print(f"  ❌ 没找到薪资信息")
                        print(f"\n  完整卡片HTML:")
                        print(f"  {str(card)[:500]}...")
                else:
                    print(f"❌ 没找到职位卡片")
                
                browser.close()
                
        except Exception as e:
            print(f"❌ 诊断失败: {e}")
    
    def diagnose_lagou(self):
        """诊断拉勾网的薪资选择器"""
        print("\n" + "="*70)
        print("🔍 拉勾网 薪资字段诊断")
        print("="*70)
        
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto("https://www.lagou.com/jobs/list_python?city=北京", timeout=15000)
                time.sleep(3)
                
                html = page.content()
                soup = BeautifulSoup(html, 'html.parser')
                
                # 找第一个职位卡片
                cards = soup.select(".con_list_item, .job-item, .job-card")
                
                if cards:
                    card = cards[0]
                    print(f"\n✅ 找到职位卡片")
                    
                    # 分析薪资字段
                    print("\n📊 薪资字段分析:")
                    
                    # 可能的选择器
                    selectors = [
                        ".salary",
                        ".job-salary",
                        ".sal",
                        ".position-salary",
                        ".salary-item",
                        "span.salary",
                    ]
                    
                    found = False
                    for selector in selectors:
                        elem = card.select_one(selector)
                        if elem:
                            text = elem.text.strip()
                            if text:
                                print(f"  ✓ {selector:30s} → {text}")
                                found = True
                    
                    if not found:
                        print(f"  ❌ 没找到薪资信息")
                        print(f"\n  完整卡片HTML:")
                        print(f"  {str(card)[:500]}...")
                else:
                    print(f"❌ 没找到职位卡片")
                
                browser.close()
                
        except Exception as e:
            print(f"❌ 诊断失败: {e}")
    
    def run_all_diagnostics(self):
        """运行所有诊断"""
        print("\n" + "="*70)
        print("🧪 薪资字段提取诊断")
        print("="*70)
        print("这个工具会分析各招聘网站的HTML结构，")
        print("找出薪资信息的正确选择器。\n")
        
        # 运行诊断
        self.diagnose_boss_direct()
        self.diagnose_zhilian()
        self.diagnose_51job()
        self.diagnose_lagou()
        
        print("\n" + "="*70)
        print("📋 诊断完成")
        print("="*70)
        print("\n✅ 上述输出会显示各网站实际的薪资字段位置")
        print("   请用这些信息更新爬虫中的选择器\n")

if __name__ == "__main__":
    diagnostic = SalaryExtractorDiagnostic()
    diagnostic.run_all_diagnostics()
