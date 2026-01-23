"""
真实HTML提取 - 使用Playwright自动等待和更通用的选择器
"""

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import time

def extract_and_analyze_boss():
    """提取Boss直聘的真实卡片HTML"""
    
    print("=" * 70)
    print("分析 Boss直聘 真实HTML")
    print("=" * 70)
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
            page = browser.new_page()
            
            print("\n1. 访问Boss直聘...")
            page.goto("https://www.zhipin.com/web/geek/job?query=Python&city=101010100", 
                     timeout=30000, wait_until='networkidle')
            
            print("2. 等待职位卡片加载...")
            # 等待任何包含职位信息的元素
            page.wait_for_selector("div", timeout=10000)
            
            time.sleep(3)
            
            print("3. 获取页面内容...")
            html = page.content()
            
            # 保存完整HTML用于调试
            with open('boss_page.html', 'w', encoding='utf-8') as f:
                f.write(html)
            print("   已保存完整HTML到 boss_page.html")
            
            soup = BeautifulSoup(html, 'html.parser')
            
            print("\n4. 寻找职位卡片...")
            # 尝试多个选择器
            card = None
            selectors = [
                ".job-card-item",
                ".job-item",
                "[class*='card']",
                "[class*='job']",
                "li",
            ]
            
            for selector in selectors:
                elements = soup.select(selector)
                if elements and len(elements) > 0:
                    # 找包含薪资信息的卡片
                    for elem in elements:
                        text = elem.get_text()
                        if 'K' in text or '万' in text:
                            card = elem
                            break
                if card:
                    print(f"   ✓ 使用选择器找到: {selector}")
                    break
            
            if not card:
                print("   ❌ 没找到职位卡片，尝试查看页面结构...")
                # 查看前几个非空元素
                for li in soup.select("li")[:3]:
                    text = li.get_text(strip=True)
                    if text:
                        print(f"\n   找到LI元素: {text[:100]}")
                        card = li
                        break
            
            if card:
                print(f"\n✅ 成功找到职位卡片\n")
                
                # 分析卡片结构
                print("=" * 70)
                print("卡片HTML结构 (前2000字符):")
                print("=" * 70)
                print(card.prettify()[:2000])
                
                print("\n" + "=" * 70)
                print("卡片中所有文本内容:")
                print("=" * 70)
                texts = card.get_text(strip=True).split('\n')
                for text in texts[:20]:
                    if text.strip():
                        print(f"  - {text.strip()}")
                
                print("\n" + "=" * 70)
                print("卡片中包含薪资的元素:")
                print("=" * 70)
                # 找所有包含K或万的元素
                for elem in card.find_all():
                    text = elem.get_text(strip=True)
                    if 'K' in text or '万' in text:
                        classes = elem.get('class', [])
                        tag = f"{elem.name}{'.' + '.'.join(classes) if classes else ''}"
                        print(f"  {tag}: {text}")
            else:
                print("❌ 无法找到职位卡片")
            
            browser.close()
            
    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    extract_and_analyze_boss()
