"""
从真实网站爬取职位卡片HTML，分析薪资字段的真实位置

这个脚本会访问真实的招聘网站，获取第一个职位卡片的HTML，
然后分析薪资信息在哪个元素中
"""

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json
import time

def analyze_boss_zhipin():
    """分析Boss直聘的真实HTML结构"""
    print("\n" + "="*70)
    print("分析 Boss直聘 HTML结构")
    print("="*70)
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
            page = browser.new_page()
            
            # 访问Boss直聘
            url = "https://www.zhipin.com/web/geek/job?query=Python&city=101010100"
            print(f"\n访问: {url}")
            page.goto(url, timeout=15000, wait_until='load')
            time.sleep(2)
            
            # 获取HTML
            html = page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # 找职位卡片
            cards = soup.select(".job-card-item, .job-item, [class*='job']")
            
            if cards:
                card = cards[0]
                print(f"\n✅ 找到职位卡片")
                print(f"\n📋 卡片HTML (前1000字符):")
                print("="*70)
                print(str(card)[:1500])
                print("="*70)
                
                # 分析所有带文本的元素
                print(f"\n🔍 卡片中所有文本内容:")
                for elem in card.find_all(string=True):
                    text = elem.strip()
                    if text and len(text) > 1:
                        print(f"  - {text[:60]}")
                
                # 查找所有带class的元素
                print(f"\n🎨 卡片中所有带class的元素:")
                for elem in card.find_all(class_=True):
                    classes = ' '.join(elem.get('class', []))
                    text = elem.get_text(strip=True)[:40]
                    if text:
                        print(f"  <{elem.name} class=\"{classes}\"> → {text}")
            else:
                print("❌ 没找到职位卡片")
            
            browser.close()
            
    except Exception as e:
        print(f"❌ 错误: {e}")

def analyze_zhaopin():
    """分析智联招聘的真实HTML结构"""
    print("\n" + "="*70)
    print("分析 智联招聘 HTML结构")
    print("="*70)
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
            page = browser.new_page()
            
            # 访问智联招聘
            url = "https://sou.zhaopin.com/jobs/searchresult.ashx?kw=Python&jl=101010100"
            print(f"\n访问: {url}")
            page.goto(url, timeout=15000, wait_until='load')
            time.sleep(2)
            
            # 获取HTML
            html = page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # 找职位卡片
            cards = soup.select(".newlist-box li, .job-item, [class*='job']")
            
            if cards:
                card = cards[0]
                print(f"\n✅ 找到职位卡片")
                print(f"\n📋 卡片HTML (前1500字符):")
                print("="*70)
                print(str(card)[:1500])
                print("="*70)
                
                # 分析所有文本
                print(f"\n🔍 卡片中所有文本内容:")
                for elem in card.find_all(string=True):
                    text = elem.strip()
                    if text and len(text) > 1:
                        print(f"  - {text[:60]}")
                
                # 查找所有带class的元素
                print(f"\n🎨 卡片中所有带class的元素:")
                for elem in card.find_all(class_=True):
                    classes = ' '.join(elem.get('class', []))
                    text = elem.get_text(strip=True)[:40]
                    if text:
                        print(f"  <{elem.name} class=\"{classes}\"> → {text}")
            else:
                print("❌ 没找到职位卡片")
            
            browser.close()
            
    except Exception as e:
        print(f"❌ 错误: {e}")

def analyze_51job():
    """分析51job的真实HTML结构"""
    print("\n" + "="*70)
    print("分析 51job HTML结构")
    print("="*70)
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
            page = browser.new_page()
            
            # 访问51job
            url = "https://search.51job.com/list/010000,000000,0000,00,9,99,python,2,1.html"
            print(f"\n访问: {url}")
            page.goto(url, timeout=15000, wait_until='load')
            time.sleep(2)
            
            # 获取HTML
            html = page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # 找职位卡片
            cards = soup.select(".j_joblist li, .joblist li, [class*='job']")
            
            if cards:
                card = cards[0]
                print(f"\n✅ 找到职位卡片")
                print(f"\n📋 卡片HTML (前1500字符):")
                print("="*70)
                print(str(card)[:1500])
                print("="*70)
                
                # 分析所有文本
                print(f"\n🔍 卡片中所有文本内容:")
                for elem in card.find_all(string=True):
                    text = elem.strip()
                    if text and len(text) > 1:
                        print(f"  - {text[:60]}")
                
                # 查找所有带class的元素
                print(f"\n🎨 卡片中所有带class的元素:")
                for elem in card.find_all(class_=True):
                    classes = ' '.join(elem.get('class', []))
                    text = elem.get_text(strip=True)[:40]
                    if text:
                        print(f"  <{elem.name} class=\"{classes}\"> → {text}")
            else:
                print("❌ 没找到职位卡片")
            
            browser.close()
            
    except Exception as e:
        print(f"❌ 错误: {e}")

def analyze_lagou():
    """分析拉勾网的真实HTML结构"""
    print("\n" + "="*70)
    print("分析 拉勾网 HTML结构")
    print("="*70)
    
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
            page = browser.new_page()
            
            # 访问拉勾网
            url = "https://www.lagou.com/jobs/list_python?city=北京"
            print(f"\n访问: {url}")
            page.goto(url, timeout=15000, wait_until='load')
            time.sleep(2)
            
            # 获取HTML
            html = page.content()
            soup = BeautifulSoup(html, 'html.parser')
            
            # 找职位卡片
            cards = soup.select(".con_list_item, .job-item, [class*='position']")
            
            if cards:
                card = cards[0]
                print(f"\n✅ 找到职位卡片")
                print(f"\n📋 卡片HTML (前1500字符):")
                print("="*70)
                print(str(card)[:1500])
                print("="*70)
                
                # 分析所有文本
                print(f"\n🔍 卡片中所有文本内容:")
                for elem in card.find_all(string=True):
                    text = elem.strip()
                    if text and len(text) > 1:
                        print(f"  - {text[:60]}")
                
                # 查找所有带class的元素
                print(f"\n🎨 卡片中所有带class的元素:")
                for elem in card.find_all(class_=True):
                    classes = ' '.join(elem.get('class', []))
                    text = elem.get_text(strip=True)[:40]
                    if text:
                        print(f"  <{elem.name} class=\"{classes}\"> → {text}")
            else:
                print("❌ 没找到职位卡片")
            
            browser.close()
            
    except Exception as e:
        print(f"❌ 错误: {e}")

if __name__ == "__main__":
    print("\n" + "="*70)
    print("真实HTML结构分析工具")
    print("="*70)
    print("这个工具会访问真实的招聘网站，")
    print("分析职位卡片的HTML结构，找出薪资字段的真实位置\n")
    
    analyze_boss_zhipin()
    analyze_zhaopin()
    analyze_51job()
    analyze_lagou()
    
    print("\n" + "="*70)
    print("分析完成")
    print("="*70)
    print("\n💡 根据上面的输出找出薪资信息的真实位置，")
    print("   然后更新爬虫中的CSS选择器\n")
