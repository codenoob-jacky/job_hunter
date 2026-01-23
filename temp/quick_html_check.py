"""
快速HTML结构分析 - 直接从爬虫获取并分析
"""

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time

def quick_analyze():
    """快速分析Boss直聘的真实HTML"""
    
    print("开始分析Boss直聘...")
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()
            
            page.goto("https://www.zhipin.com/web/geek/job?query=Python&city=101010100", timeout=10000)
            time.sleep(2)
            
            html = page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # 找到第一个职位卡片
            card = soup.select_one(".job-card-item")
            
            if card:
                print("\n找到职位卡片!")
                print("\n=== 完整HTML ===")
                print(card.prettify()[:2000])
                print("\n...\n")
                
                # 找所有可能的薪资元素
                print("\n=== 分析薪资字段 ===")
                
                # 查找所有包含数字和K的文本
                for elem in card.find_all():
                    text = elem.get_text(strip=True)
                    if 'K' in text or '万' in text or '-' in text:
                        classes = ' '.join(elem.get('class', []))
                        tag_info = f"{elem.name}.{classes}" if classes else elem.name
                        print(f"{tag_info}: {text[:50]}")
            else:
                print("没找到职位卡片")
            
            browser.close()
            
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    quick_analyze()
