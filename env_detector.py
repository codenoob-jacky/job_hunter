"""
环境检测工具 - 自动识别运行环境

用途：
- 本地开发：使用 Edge 浏览器，显示界面
- Render部署：使用 Chromium 无头模式
"""

import os
import platform

def is_render_environment() -> bool:
    """检测是否在 Render 环境"""
    return os.getenv("RENDER") == "true" or os.getenv("IS_RENDER") == "true"

def is_github_actions() -> bool:
    """检测是否在 GitHub Actions"""
    return os.getenv("GITHUB_ACTIONS") == "true"

def is_production() -> bool:
    """检测是否生产环境"""
    return is_render_environment() or is_github_actions()

def get_browser_config() -> dict:
    """获取浏览器配置"""
    if is_production():
        # 生产环境：无头模式
        return {
            "headless": True,
            "channel": None,  # 使用默认 Chromium
            "args": [
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-gpu',
                '--disable-blink-features=AutomationControlled'
            ]
        }
    else:
        # 本地开发：尝试使用 Edge
        system = platform.system()
        if system == "Windows":
            return {
                "headless": False,
                "channel": "msedge",  # Windows Edge
                "args": ['--disable-blink-features=AutomationControlled']
            }
        elif system == "Darwin":  # macOS
            return {
                "headless": False,
                "channel": "msedge",  # macOS Edge
                "args": ['--disable-blink-features=AutomationControlled']
            }
        else:  # Linux
            return {
                "headless": False,
                "channel": None,  # Linux 用 Chromium
                "args": ['--disable-blink-features=AutomationControlled']
            }

def print_environment_info():
    """打印环境信息"""
    print("="*50)
    print("环境检测")
    print("="*50)
    print(f"操作系统: {platform.system()} {platform.release()}")
    print(f"Python版本: {platform.python_version()}")
    print(f"是否Render: {is_render_environment()}")
    print(f"是否GitHub Actions: {is_github_actions()}")
    print(f"是否生产环境: {is_production()}")
    
    config = get_browser_config()
    print(f"\n浏览器配置:")
    print(f"  无头模式: {config['headless']}")
    print(f"  浏览器: {config['channel'] or 'Chromium'}")
    print("="*50)

if __name__ == "__main__":
    print_environment_info()
