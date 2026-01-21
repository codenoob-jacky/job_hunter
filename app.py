from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
from job_hunter_crew import JobHunterCrew
import os

app = FastAPI(title="AI求职助手")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化 Multi-Agent 系统
API_KEY = os.getenv("DASHSCOPE_API_KEY", "sk-884658c702be4fb28ea9fd6204908690")
job_hunter = JobHunterCrew(api_key=API_KEY)

# 请求模型
class JobHuntRequest(BaseModel):
    resume: str
    target_position: Optional[str] = None

# 求职分析接口
@app.post("/api/job/analyze")
async def analyze_job_hunt(request: JobHuntRequest):
    """
    Multi-Agent 求职分析
    - 简历分析 Agent
    - 职位匹配 Agent
    - 简历优化 Agent
    - 面试准备 Agent
    """
    try:
        result = job_hunter.analyze_and_match(
            resume=request.resume,
            target_position=request.target_position
        )
        return result
    except Exception as e:
        print(f"分析错误: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

# 简历上传接口
@app.post("/api/job/upload-resume")
async def upload_resume(file: UploadFile = File(...)):
    """上传简历文件（支持 txt, pdf, docx）"""
    try:
        content = await file.read()
        # 简单处理：假设是文本文件
        resume_text = content.decode('utf-8')
        return {
            "success": True,
            "data": {"resume": resume_text}
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 健康检查
@app.get("/health")
async def health_check():
    return {"status": "healthy", "agents": 4}

# 前端页面
@app.get("/")
async def read_index():
    return FileResponse("./index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
