"""
集成持久爬虫的FastAPI服务
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import asyncio
import os

# 导入组件
try:
    from job_hunter_crew import JobHunterCrew
    from persistent_crawler import persistent_crawler
    CREW_AVAILABLE = True
except ImportError:
    CREW_AVAILABLE = False

app = FastAPI(title="AI求职助手 - 持久爬虫版")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化Multi-Agent系统
if CREW_AVAILABLE:
    API_KEY = os.getenv("DASHSCOPE_API_KEY", "sk-884658c702be4fb28ea9fd6204908690")
    job_hunter = JobHunterCrew(api_key=API_KEY)

# 请求模型
class JobHuntRequest(BaseModel):
    resume: str
    target_position: Optional[str] = None

# 求职分析接口
@app.post("/api/job/analyze")
async def analyze_job_hunt(request: JobHuntRequest):
    """Multi-Agent 求职分析"""
    if not CREW_AVAILABLE:
        raise HTTPException(status_code=500, detail="Multi-Agent系统不可用")
    
    try:
        result = job_hunter.analyze_and_match(
            resume=request.resume,
            target_position=request.target_position
        )
        return result
    except Exception as e:
        print(f"分析错误: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# 爬虫控制接口
@app.post("/api/crawler/start")
async def start_crawler(background_tasks: BackgroundTasks):
    """启动持久爬虫"""
    if persistent_crawler.is_running:
        return {"message": "爬虫已在运行中", "status": persistent_crawler.get_status()}
    
    # 在后台启动爬虫
    background_tasks.add_task(persistent_crawler.start_crawling)
    return {"message": "持久爬虫已启动", "config": "10分钟/次, 20个职位/次"}

@app.post("/api/crawler/stop")
async def stop_crawler():
    """停止持久爬虫"""
    persistent_crawler.stop()
    return {"message": "持久爬虫已停止", "final_status": persistent_crawler.get_status()}

@app.get("/api/crawler/status")
async def get_crawler_status():
    """获取爬虫状态"""
    return {
        "crawler_status": persistent_crawler.get_status(),
        "message": "运行中" if persistent_crawler.is_running else "已停止"
    }

# 健康检查
@app.get("/health")
async def health_check():
    return {
        "status": "healthy", 
        "agents": 4 if CREW_AVAILABLE else 0,
        "crawler": "available" if persistent_crawler else "unavailable"
    }

# 前端页面
@app.get("/")
async def read_index():
    return FileResponse("./index.html")

# 启动时自动开始爬虫
@app.on_event("startup")
async def startup_event():
    """应用启动时的操作"""
    print("🚀 AI求职助手启动")
    print("📡 持久爬虫已准备就绪")
    print("💡 访问 /api/crawler/start 启动自动爬虫")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)