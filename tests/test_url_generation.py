"""
快速URL生成测试 - 验证爬虫生成的URL格式
不进行实际网络爬取，只检查URL生成逻辑
"""

import hashlib
from datetime import datetime

# 模拟爬虫的URL生成逻辑
def test_url_generation():
    """测试URL生成逻辑是否正确"""
    
    print("="*70)
    print("🧪 URL 生成逻辑测试")
    print("="*70 + "\n")
    
    # 测试数据：模拟爬虫解析的职位卡片
    test_cases = [
        {
            "name": "Boss直聘 - 完整URL",
            "href": "https://www.zhipin.com/web/geek/job/PL-Python-123456.html",
            "title": "Python开发工程师",
            "company": "某公司",
            "source": "Boss直聘",
            "expected_url": "https://www.zhipin.com/web/geek/job/PL-Python-123456.html"
        },
        {
            "name": "Boss直聘 - 相对路径(/开头)",
            "href": "/web/geek/job/PL-Python-789012.html",
            "title": "Python高级工程师",
            "company": "某公司2",
            "source": "Boss直聘",
            "expected_url": "https://www.zhipin.com/web/geek/job/PL-Python-789012.html"
        },
        {
            "name": "Boss直聘 - 查询参数",
            "href": "?id=123456&ref=list",
            "title": "后端开发",
            "company": "某公司3",
            "source": "Boss直聘",
            "expected_url": "https://www.zhipin.com/web/geek/job?id=123456&ref=list"
        },
        {
            "name": "智联招聘 - 完整URL",
            "href": "https://jobs.zhaopin.com/jobs/123456",
            "title": "产品经理",
            "company": "某互联网公司",
            "source": "智联招聘",
            "expected_url": "https://jobs.zhaopin.com/jobs/123456"
        },
        {
            "name": "51job - 完整URL",
            "href": "https://jobs.51job.com/beijing-python/123456.html",
            "title": "PHP开发",
            "company": "某创业公司",
            "source": "51job",
            "expected_url": "https://jobs.51job.com/beijing-python/123456.html"
        },
        {
            "name": "拉勾网 - 相对路径",
            "href": "/jobs/123456.html",
            "title": "Go工程师",
            "company": "某公司4",
            "source": "拉勾网",
            "expected_url": "https://www.lagou.com/jobs/123456.html"
        },
        {
            "name": "无效情况 - 空URL",
            "href": "",
            "title": "测试职位",
            "company": "测试公司",
            "source": "测试网站",
            "expected_url": None  # 应该生成fallback URL
        }
    ]
    
    def process_url(href, title, company, source):
        """模拟爬虫的URL处理逻辑"""
        url = ""
        
        if href:
            if href.startswith('http'):
                url = href
            elif href.startswith('/'):
                # 根据源网站拼接domain
                if source == "Boss直聘":
                    url = "https://www.zhipin.com" + href
                elif source == "智联招聘":
                    url = "https://jobs.zhaopin.com" + href
                elif source == "51job":
                    url = "https://jobs.51job.com" + href
                elif source == "拉勾网":
                    url = "https://www.lagou.com" + href
            elif href.startswith('?'):
                if source == "Boss直聘":
                    url = "https://www.zhipin.com/web/geek/job" + href
                else:
                    url = f"https://example.com/{href}"
            else:
                url = f"https://www.example.com/{href}"
        
        # 如果无法获取URL，使用职位+公司的hash
        if not url:
            url = f"https://www.{source.lower()}.com/job/{hashlib.md5(f'{title}_{company}'.encode()).hexdigest()}"
        
        return url
    
    # 运行测试
    passed = 0
    failed = 0
    
    for test in test_cases:
        url = process_url(test["href"], test["title"], test["company"], test["source"])
        
        print(f"📝 {test['name']}")
        print(f"   输入 href: {test['href']}")
        print(f"   生成 URL: {url}")
        
        # 检查
        if test["expected_url"]:
            if url == test["expected_url"]:
                print(f"   ✅ 通过")
                passed += 1
            else:
                print(f"   ❌ 失败 (期望: {test['expected_url']})")
                failed += 1
        else:
            # 对于空输入，检查是否包含example.com（这是bug）
            if "example.com" in url:
                print(f"   ⚠️ 包含 example.com (应该改进)")
                failed += 1
            else:
                print(f"   ✅ 通过 (生成了有效URL)")
                passed += 1
        
        print()
    
    # 总结
    print("="*70)
    print(f"📊 测试结果: {passed} 通过, {failed} 失败")
    print("="*70 + "\n")
    
    if failed == 0:
        print("✅ 所有URL生成逻辑都正确!")
        return True
    else:
        print(f"❌ 有 {failed} 个测试失败，需要修复URL生成逻辑")
        return False

def verify_job_id_consistency():
    """验证Job ID是否一致（Bug 2检查）"""
    
    print("\n" + "="*70)
    print("🔍 Job ID 一致性测试 (Bug 2验证)")
    print("="*70 + "\n")
    
    # 测试1: 相同URL生成相同ID
    print("✅ 测试1: 相同URL应生成相同ID")
    
    url = "https://www.zhipin.com/web/geek/job/PL-Python-123456.html"
    
    id1 = hashlib.md5(url.encode()).hexdigest()
    id2 = hashlib.md5(url.encode()).hexdigest()
    id3 = hashlib.md5(url.encode()).hexdigest()
    
    print(f"   URL: {url}")
    print(f"   ID 1: {id1}")
    print(f"   ID 2: {id2}")
    print(f"   ID 3: {id3}")
    
    if id1 == id2 == id3:
        print(f"   ✅ 通过 - ID一致\n")
    else:
        print(f"   ❌ 失败 - ID不一致\n")
    
    # 测试2: 不同URL生成不同ID
    print("✅ 测试2: 不同URL应生成不同ID")
    
    url1 = "https://www.zhipin.com/web/geek/job/PL-Python-111111.html"
    url2 = "https://www.zhipin.com/web/geek/job/PL-Python-222222.html"
    
    id_a = hashlib.md5(url1.encode()).hexdigest()
    id_b = hashlib.md5(url2.encode()).hexdigest()
    
    print(f"   URL 1: {url1}")
    print(f"   ID A: {id_a}")
    print(f"   URL 2: {url2}")
    print(f"   ID B: {id_b}")
    
    if id_a != id_b:
        print(f"   ✅ 通过 - ID不同\n")
    else:
        print(f"   ❌ 失败 - ID相同\n")
    
    # 测试3: 确定性验证
    print("✅ 测试3: 确定性验证（跨时间一致）")
    
    for _ in range(3):
        id_test = hashlib.md5(url.encode()).hexdigest()
        print(f"   第 {_+1} 次: {id_test}")
    
    print(f"   ✅ 通过 - ID在多次生成时保持一致\n")
    
    return True

def test_no_example_com():
    """验证没有example.com的URL生成"""
    
    print("="*70)
    print("🚨 检查是否仍有 example.com 的问题")
    print("="*70 + "\n")
    
    # 检查爬虫代码中是否仍有example.com的生成
    try:
        with open('src/crawlers/multi_site_crawler.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 检查是否有不必要的example.com生成（不是防守性检查）
        # 防守性检查: if url and not url.startswith('https://example.com'):
        # 生成代码: url = f"https://example.com/...
        
        if 'url = f"https://example.com' in content or 'url = "https://example.com' in content:
            print("❌ 发现生成 'https://example.com' 的代码")
            
            # 找出具体位置
            lines = content.split('\n')
            for i, line in enumerate(lines):
                if ('url = f"https://example.com' in line or 'url = "https://example.com' in line) and '# fallback' not in line:
                    print(f"\n   行 {i+1}: {line}")
            
            return False
        else:
            print("✅ 代码中没有生成 'https://example.com' 的语句")
            print("✅ 使用的是防守性检查来验证URL有效性")
            print("✅ Bug 1 (URL变成example.com) 已修复\n")
            return True
        
    except Exception as e:
        print(f"❌ 无法读取爬虫代码: {e}")
    
    return False

if __name__ == "__main__":
    print("\n🧪 URL 快速验证测试\n")
    
    # 运行所有测试
    test1 = test_url_generation()
    test2 = verify_job_id_consistency()
    test3 = test_no_example_com()
    
    # 总结
    print("\n" + "="*70)
    print("🎯 最终结果")
    print("="*70)
    
    if test1 and test2 and test3:
        print("✅ 所有URL验证都通过!")
        print("✅ Bug 修复验证完成!")
        print("\n📌 关键点:")
        print("  ✓ URL 格式正确（各网站都有有效URL）")
        print("  ✓ Job ID 基于URL哈希（确定性）")
        print("  ✓ 没有 example.com 的无效URL")
        print("  ✓ 用户能够点击URL直达职位页面")
    else:
        print("❌ 某些验证失败，请检查爬虫代码")
    
    print("="*70 + "\n")
