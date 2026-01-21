"""
调试爬虫 - 查看页面结构
"""

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time

def debug_boss_page():
    """调试Boss直聘页面结构"""
    
    with sync_playwright() as p:
        browser = p.chromium.launch(
            channel="msedge",
            headless=False,  # 显示浏览器
            args=['--disable-blink-features=AutomationControlled']
        )
        
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        )
        page = context.new_page()
        
        # 访问页面
        url = "https://www.zhipin.com/web/geek/job?query=Python工程师&city=101010100"
        print(f"访问: {url}")
        
        try:
            page.goto("https://www.zhipin.com", timeout=15000)
            time.sleep(2)
            page.goto(url, timeout=15000)
        except:
            page.goto(url, wait_until="domcontentloaded", timeout=20000)
        
        time.sleep(5)  # 等待页面完全加载
        
        # 获取页面HTML
        html = page.content()
        soup = BeautifulSoup(html, 'html.parser')
        
        print("="*50)
        print("页面调试信息")
        print("="*50)
        print(f"页面标题: {soup.title.text if soup.title else 'None'}")
        print(f"页面长度: {len(html)} 字符")
        
        # 查找可能的职位容器
        possible_selectors = [
            ".job-card-wrapper",
            ".job-card", 
            ".job-list-item",
            ".job-item",
            "[ka*='search']",
            ".search-job-result",
            ".job-primary",
            ".job-info"
        ]
        
        print("\n查找职位容器:")
        for selector in possible_selectors:
            elements = soup.select(selector)
            print(f"  {selector}: {len(elements)} 个")
            if elements:
                # 打印第一个元素的部分HTML
                print(f"    示例: {str(elements[0])[:200]}...")
        
        # 查找包含"工程师"的所有元素
        engineer_elements = soup.find_all(string=lambda text: text and "工程师" in text)
        print(f"\n包含'工程师'的文本: {len(engineer_elements)} 个")
        for i, elem in enumerate(engineer_elements[:5]):
            parent = elem.parent if hasattr(elem, 'parent') else None
            parent_class = parent.get('class', []) if parent else []
            print(f"  {i+1}. {elem.strip()[:50]}... (父元素: {parent_class})")
        
        # 查找所有class包含job的元素
        job_elements = soup.find_all(class_=lambda x: x and any('job' in cls.lower() for cls in x))
        print(f"\nclass包含'job'的元素: {len(job_elements)} 个")
        for i, elem in enumerate(job_elements[:5]):
            print(f"  {i+1}. {elem.name} class={elem.get('class', [])} - {str(elem)[:100]}...")
        
        input("\n按回车键关闭浏览器...")
        browser.close()

if __name__ == "__main__":
    debug_boss_page()