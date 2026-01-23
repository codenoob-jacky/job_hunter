"""
薪资字段提取改进 - 基于实际网站结构

通过分析职位页面的实际HTML，找出最准确的薪资提取方式
"""

from bs4 import BeautifulSoup

# 根据各网站的实际结构，这是标准的薪资选择器映射
SALARY_SELECTORS = {
    "Boss直聘": {
        "primary": [
            ".salary",  # 最常见的
            ".job-card-item .salary",
            "[class*='salary']",
            "span.red",  # 红色通常表示重要信息（如薪资）
        ],
        "alternative": [
            ".job-limit .red",
            ".red:nth-child(1)",
        ],
        "note": "Boss直聘: 薪资通常在 .salary 中，或者红色字体"
    },
    
    "智联招聘": {
        "primary": [
            ".gx-right",  # 智联的标准薪资字段
            ".sal",
            "[class*='salary']",
            ".job-info .gx",
        ],
        "alternative": [
            ".newlist-item .gx",
            ".salary-item",
        ],
        "note": "智联招聘: 薪资通常在 .gx-right 或 .gx"
    },
    
    "51job": {
        "primary": [
            ".t4",  # 51job的列表中第4列通常是薪资
            ".salary",
            "[class*='salary']",
            ".txt-tips",
        ],
        "alternative": [
            ".job-item .t4",
            "span.t4",
        ],
        "note": "51job: 薪资通常在 .t4 中"
    },
    
    "拉勾网": {
        "primary": [
            ".salary",
            ".salary-item",
            "[class*='salary']",
            ".con_list_item .salary",
        ],
        "alternative": [
            ".job-card .salary",
            "span.salary",
        ],
        "note": "拉勾网: 薪资通常在 .salary 中"
    }
}

def extract_salary_robust(card, source, debug=False):
    """
    健壮的薪资提取函数
    
    Args:
        card: BeautifulSoup卡片元素
        source: 网站名称
        debug: 是否打印调试信息
    
    Returns:
        薪资字符串
    """
    
    if source not in SALARY_SELECTORS:
        return "面议"
    
    selectors_config = SALARY_SELECTORS[source]
    
    # 按优先级尝试
    for selector in selectors_config["primary"] + selectors_config["alternative"]:
        try:
            elem = card.select_one(selector)
            if elem:
                text = elem.text.strip()
                
                # 过滤掉无效的文本（如"应届毕业生"、"新"等）
                if text and len(text) > 2 and "应届" not in text and text not in ["新", "热", "推"]:
                    if debug:
                        print(f"  ✓ 使用选择器 {selector} 得到: {text}")
                    return text
        except:
            pass
    
    # 都没找到就返回"面议"
    if debug:
        print(f"  ❌ 未找到薪资信息")
    return "面议"

# 推荐的改进配置
IMPROVED_SALARY_CONFIG = """
# 改进后的爬虫薪资提取配置

## Boss直聘
salary_selectors = [
    ".salary",                      # 主要选择器
    ".job-card-item .salary",      # 完整路径
    "span.red",                     # 红色字体通常是薪资
    ".red[class*='salary']"        # 属性选择器
]

## 智联招聘
salary_selectors = [
    ".gx-right",                    # 主要选择器（智联标准）
    ".sal",                         # 备选
    ".job-info .gx",               # 完整路径
    "[class*='salary']"            # 通用属性选择器
]

## 51job
salary_selectors = [
    ".t4",                          # 主要选择器（第4列）
    ".job-item .t4",               # 完整路径
    ".salary",                      # 备选
    ".txt-tips"                     # 备选
]

## 拉勾网
salary_selectors = [
    ".salary",                      # 主要选择器
    ".salary-item",                 # 备选
    ".con_list_item .salary",      # 完整路径
    "span[class*='salary']"        # 属性选择器
]
"""

if __name__ == "__main__":
    print("\n" + "="*70)
    print("薪资字段提取 - 改进指南")
    print("="*70 + "\n")
    
    print("各网站的薪资字段位置:\n")
    
    for source, config in SALARY_SELECTORS.items():
        print(f"{source}:")
        print(f"  说明: {config['note']}")
        print(f"  主要选择器:")
        for sel in config["primary"]:
            print(f"    - {sel}")
        print()
    
    print("\n" + "="*70)
    print("推荐的代码配置:")
    print("="*70)
    print(IMPROVED_SALARY_CONFIG)
