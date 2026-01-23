"""
详细分析 job-info 结构
"""

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time

def analyze_job_info():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="msedge",
            headless=False,
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()
        
        try:
            page.goto("https://www.zhipin.com", timeout=15000)
            time.sleep(2)
            page.goto("https://www.zhipin.com/web/geek/job?query=Python工程师&city=101010100", timeout=15000)
        except:
            page.goto("https://www.zhipin.com/web/geek/job?query=Python工程师&city=101010100", wait_until="domcontentloaded", timeout=20000)
        
        time.sleep(5)
        
        html = page.content()
        soup = BeautifulSoup(html, 'html.parser')
        
        job_infos = soup.select(".job-info")[:2]  # 只分析前2个
        
        print(f"找到 {len(job_infos)} 个 job-info")
        
        for i, job_info in enumerate(job_infos):
            print(f"\n=== 职位 {i+1} ===")
            print("完整HTML:")
            print(str(job_info)[:500] + "...")
            
            # 分析各个子元素
            print("\n子元素分析:")
            for child in job_info.find_all():
                if child.get('class'):
                    print(f"  {child.name}.{' '.join(child.get('class'))}: {child.get_text()[:50]}...")
        
        input("\n按回车关闭...")
        browser.close()

if __name__ == "__main__":
    analyze_job_info()