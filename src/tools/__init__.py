"""Tools module - 工具模块"""

from .env_detector import get_browser_config, is_production
from .hot_jobs_analyzer import HotJobsAnalyzer

__all__ = [
    "get_browser_config",
    "is_production",
    "HotJobsAnalyzer",
]

# 兼容导入：有些代码期望在 `src.tools` 下能获取 `JobSearchTool`。
# 尝试从包内或仓库根导入，如果不存在则留空（调用方应降级处理）。
try:
    from .job_search_tool import JobSearchTool  # if moved into src/tools
    __all__.append("JobSearchTool")
except Exception:
    try:
        from ..job_search_tool import JobSearchTool  # relative to src package
        __all__.append("JobSearchTool")
    except Exception:
        try:
            from job_search_tool import JobSearchTool  # top-level script
            __all__.append("JobSearchTool")
        except Exception:
            JobSearchTool = None
