"""
直接在爬虫中添加HTML调试 - 保存第一个职位卡片的HTML到文件
"""

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time

# 直接使用爬虫的逻辑
def debug_crawl_boss():
    print("\n开始爬取Boss直聘第一个职位卡片...\n")
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            )
            page = context.new_page()
            
            url = "https://www.zhipin.com/web/geek/job?query=Python&city=101010100"
            print(f"访问: {url}")
            page.goto(url, timeout=15000)
            time.sleep(3)
            
            # 滚动加载
            page.evaluate("window.scrollBy(0, 500)")
            time.sleep(1)
            
            html = page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # 保存完整页面
            with open('boss_full_page.html', 'w', encoding='utf-8') as f:
                f.write(html)
            print("✓ 完整页面已保存到 boss_full_page.html\n")
            
            # 查找卡片
            cards = soup.select(".job-card-item, .job-item, li[class*='job']")
            print(f"找到 {len(cards)} 个可能的职位卡片\n")
            
            if cards:
                card = cards[0]
                
                # 保存第一个卡片的HTML
                with open('boss_first_card.html', 'w', encoding='utf-8') as f:
                    f.write(card.prettify())
                print("✓ 第一个卡片HTML已保存到 boss_first_card.html\n")
                
                # 打印分析
                print("=" * 70)
                print("卡片内容分析:")
                print("=" * 70)
                text_content = card.get_text(strip=True)
                lines = text_content.split('\n')
                for i, line in enumerate(lines[:30], 1):
                    line = line.strip()
                    if line:
                        print(f"{i:2d}. {line}")
                
                print("\n" + "=" * 70)
                print("寻找薪资信息:")
                print("=" * 70)
                for elem in card.find_all(['span', 'div', 'p', 'em']):
                    text = elem.get_text(strip=True)
                    if text and ('K' in text or '-' in text) and len(text) < 30:
                        classes = '.'.join(elem.get('class', []))
                        print(f"<{elem.name} class=\"{classes}\">: {text}")
            
            browser.close()
            
    except Exception as e:
        print(f"错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_crawl_boss()
