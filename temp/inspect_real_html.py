#!/usr/bin/env python3
"""
直接从网站获取HTML并分析真实结构 - 用于找到真实的CSS选择器
"""

import sys
import json
from bs4 import BeautifulSoup

# 在这里手动粘贴从浏览器开发者工具复制的HTML代码
BOSS_SAMPLE_HTML = """
将你从Boss网页的<li class="job-card-item">（或类似的容器）中复制的HTML粘贴到这里
"""

ZHILIAN_SAMPLE_HTML = """
将你从智联网页的职位卡片HTML粘贴到这里
"""

JOB51_SAMPLE_HTML = """
将你从51job网页的职位卡片HTML粘贴到这里
"""

LAGOU_SAMPLE_HTML = """
将你从拉勾网页的职位卡片HTML粘贴到这里
"""


def analyze_html(html: str, site_name: str):
    """分析HTML并找出有用的CSS选择器"""
    
    if not html or "粘贴" in html:
        print(f"\n⚠️ {site_name}: HTML未填充，跳过\n")
        return
    
    print(f"\n{'='*60}")
    print(f"分析 {site_name} HTML 结构")
    print(f"{'='*60}")
    
    soup = BeautifulSoup(html, 'html.parser')
    
    # 1. 找薪资字段
    print("\n🔍 寻找薪资信息...")
    print("-" * 40)
    
    # 常见薪资相关的关键词
    salary_keywords = ["salary", "薪", "K", "万", "年", "月"]
    
    # 找所有文本中包含薪资相关信息的元素
    for elem in soup.find_all(['span', 'div', 'p', 'a']):
        text = elem.get_text(strip=True)
        # 判断是否包含薪资信息（比如"15-25K"或"15K-25K"）
        if any(char in text for char in ['K', '万', '-']) and len(text) < 20 and len(text) > 2:
            class_name = elem.get('class', ['无'])
            id_name = elem.get('id', '')
            
            print(f"✓ 文本: '{text}'")
            print(f"  标签: <{elem.name}>")
            print(f"  class: {class_name}")
            if id_name:
                print(f"  id: {id_name}")
            print(f"  CSS选择器: {elem.name}.{'.'.join(class_name) if class_name != ['无'] else ''}")
            print()
    
    # 2. 找职位名称
    print("\n🔍 寻找职位名称...")
    print("-" * 40)
    for elem in soup.find_all(['h1', 'h2', 'h3', 'span', 'a']):
        text = elem.get_text(strip=True)
        class_name = elem.get('class', [])
        
        # 常见的职位名称（不能太长，通常是中文+编程语言）
        if 10 < len(text) < 50 and any(keyword in text for keyword in ['Python', 'Java', 'Go', 'PHP', 'JavaScript', 'React', 'Vue', 'Node']):
            print(f"✓ 文本: '{text}'")
            print(f"  标签: <{elem.name}>")
            print(f"  class: {class_name}")
            print()
    
    # 3. 找公司名称
    print("\n🔍 寻找公司名称...")
    print("-" * 40)
    for elem in soup.find_all(['span', 'div', 'p', 'a']):
        text = elem.get_text(strip=True)
        class_name = elem.get('class', [])
        
        if 'company' in ''.join(str(c) for c in class_name).lower() or any(keyword in ''.join(str(c) for c in class_name).lower() for keyword in ['firm', '公司', 'corp']):
            print(f"✓ 文本: '{text}'")
            print(f"  class: {class_name}")
            print()
    
    # 4. 打印整个HTML结构用于手动检查
    print("\n📄 完整HTML结构（格式化）:")
    print("-" * 40)
    print(soup.prettify()[:2000])  # 只打印前2000字符
    print("\n... (内容过长，已截断)")
    
    # 5. 总结所有class和id
    print("\n📋 所有 class 和 id 属性:")
    print("-" * 40)
    all_classes = set()
    all_ids = set()
    
    for elem in soup.find_all():
        classes = elem.get('class', [])
        elem_id = elem.get('id', '')
        
        if classes:
            all_classes.update(classes)
        if elem_id:
            all_ids.add(elem_id)
    
    print("Classes 找到:")
    for cls in sorted(list(all_classes))[:20]:
        print(f"  - .{cls}")
    
    print("\nIDs 找到:")
    for id_name in sorted(list(all_ids))[:10]:
        print(f"  - #{id_name}")


if __name__ == "__main__":
    print("""
    使用说明：
    1. 打开招聘网站（Boss/智联/51job/拉勾）
    2. 按 F12 打开开发者工具
    3. 找到一个职位卡片元素（<li>, <div class="job-item"> 等）
    4. 右键 → "检查元素" 
    5. 复制整个职位卡片的 HTML（从开始标签到结束标签）
    6. 粘贴到本脚本中的对应位置（BOSS_SAMPLE_HTML 等）
    7. 运行本脚本，分析真实的CSS选择器
    """)
    
    analyze_html(BOSS_SAMPLE_HTML, "Boss直聘")
    analyze_html(ZHILIAN_SAMPLE_HTML, "智联招聘")
    analyze_html(JOB51_SAMPLE_HTML, "51job")
    analyze_html(LAGOU_SAMPLE_HTML, "拉勾网")
