import os
os.environ["OPENAI_API_KEY"] = "dummy"  # 设置虚拟值避免CrewAI报错

from crewai import Agent, Task, Crew, Process
from langchain_community.chat_models import ChatTongyi
from pydantic import BaseModel, Field
from typing import List, Dict
import os
from job_search_tool import JobSearchTool

# 数据模型
class ResumeAnalysis(BaseModel):
    """简历分析结果"""
    skills: List[str] = Field(description="技能列表")
    experience_years: int = Field(description="工作年限")
    education: str = Field(description="最高学历")
    strengths: List[str] = Field(description="核心优势")
    target_roles: List[str] = Field(description="适合的岗位")

class JobMatch(BaseModel):
    """职位匹配结果"""
    job_title: str = Field(description="职位名称")
    company: str = Field(description="公司名称")
    match_score: int = Field(description="匹配度 0-100")
    match_reasons: List[str] = Field(description="匹配原因")
    salary_range: str = Field(description="薪资范围")

class JobHunterCrew:
    """Multi-Agent 求职助手"""
    
    def __init__(self, api_key: str = None):
        # 初始化通义千问
        self.llm = ChatTongyi(
            model="qwen-plus",
            dashscope_api_key=api_key or os.getenv("DASHSCOPE_API_KEY"),
            temperature=0.7
        )
        
        # 初始化职位搜索工具
        self.job_search = JobSearchTool()
        
        # 创建 4 个专业 Agent
        self.resume_analyzer = self._create_resume_analyzer()
        self.job_matcher = self._create_job_matcher()
        self.resume_optimizer = self._create_resume_optimizer()
        self.interview_coach = self._create_interview_coach()
    
    def _create_resume_analyzer(self) -> Agent:
        """简历分析师 Agent"""
        return Agent(
            role="资深简历分析师",
            goal="深度分析求职者简历，提取关键信息和竞争优势",
            backstory="""你是一位有15年经验的HR专家，擅长从简历中发现候选人的亮点。
            你能准确评估候选人的技能水平、工作经验和职业发展潜力。""",
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
    
    def _create_job_matcher(self) -> Agent:
        """职位匹配师 Agent"""
        return Agent(
            role="职位匹配专家",
            goal="根据简历分析结果，匹配最合适的工作机会",
            backstory="""你是猎头公司的金牌顾问，对各行业岗位需求了如指掌。
            你能精准匹配候选人与职位，成功率高达90%。""",
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
    
    def _create_resume_optimizer(self) -> Agent:
        """简历优化师 Agent"""
        return Agent(
            role="简历优化大师",
            goal="针对目标岗位，优化简历内容，提高面试邀约率",
            backstory="""你是专业的简历撰写顾问，帮助数千人成功拿到offer。
            你知道如何用关键词、量化成果和STAR法则打造完美简历。""",
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
    
    def _create_interview_coach(self) -> Agent:
        """面试教练 Agent"""
        return Agent(
            role="面试辅导教练",
            goal="为候选人准备面试题和答题策略，提高面试成功率",
            backstory="""你是面试培训专家，曾在Google、阿里等大厂担任面试官。
            你了解各类面试套路，能帮助候选人完美应对各种问题。""",
            llm=self.llm,
            verbose=True,
            allow_delegation=False
        )
    
    def analyze_and_match(self, resume: str, target_position: str = None) -> Dict:
        """
        完整的求职流程：分析 → 匹配 → 优化 → 准备
        
        Args:
            resume: 简历内容
            target_position: 目标职位（可选）
        """
        
        # Task 1: 分析简历
        analyze_task = Task(
            description=f"""分析以下简历，提取关键信息：
            
简历内容：
{resume}

请提供：
1. 技能列表（技术栈、软技能）
2. 工作年限
3. 学历背景
4. 核心竞争力（3-5条）
5. 适合的岗位类型（3-5个）
6. 薪资范围估算""",
            agent=self.resume_analyzer,
            expected_output="详细的简历分析报告，包含技能、经验、优势和职业方向"
        )
        
        # 搜索最新职位
        search_keywords = target_position or "Python工程师"  # 默认关键词
        latest_jobs = self.job_search.search_jobs(search_keywords, city="北京", limit=5)
        
        jobs_info = "\n".join([
            f"{i+1}. {job['title']} @ {job['company']}\n   薪资: {job['salary']} | 发布: {job['posted_date']}\n   要求: {', '.join(job['requirements'])}"
            for i, job in enumerate(latest_jobs)
        ])
        
        # Task 2: 匹配职位（使用真实职位数据）
        match_task = Task(
            description=f"""基于简历分析结果，从以下最新职位中推荐最匹配的。

目标职位：{target_position or '根据简历推荐'}

最新职位列表（{latest_jobs[0]['posted_date']} 更新）：
{jobs_info}

请提供：
1. 从上述职位中选择最匹配的3个
2. 每个职位的匹配度评分（0-100）
3. 详细匹配原因（对比简历和职位要求）
4. 职业发展建议
5. 如何提高竞争力""",
            agent=self.job_matcher,
            expected_output="职位推荐列表，包含匹配度、原因和发展建议",
            context=[analyze_task]  # 依赖简历分析结果
        )
        
        # Task 3: 优化简历
        optimize_task = Task(
            description="""针对推荐的职位，优化简历内容。

请提供：
1. 简历优化建议（格式、内容、关键词）
2. 针对目标岗位的定制版简历
3. 需要突出的技能和项目
4. 需要弱化或删除的内容
5. 简历亮点打造（量化成果、STAR法则）""",
            agent=self.resume_optimizer,
            expected_output="简历优化方案和定制版简历",
            context=[analyze_task, match_task]
        )
        
        # Task 4: 面试准备
        interview_task = Task(
            description="""为候选人准备面试材料。

请提供：
1. 常见面试题（10-15题）
2. 每道题的参考答案
3. 行为面试题（STAR法则）
4. 技术面试重点
5. 薪资谈判策略
6. 面试注意事项""",
            agent=self.interview_coach,
            expected_output="完整的面试准备指南，包含题目、答案和策略",
            context=[analyze_task, match_task, optimize_task]
        )
        
        # 创建 Crew（团队协作）
        crew = Crew(
            agents=[
                self.resume_analyzer,
                self.job_matcher,
                self.resume_optimizer,
                self.interview_coach
            ],
            tasks=[
                analyze_task,
                match_task,
                optimize_task,
                interview_task
            ],
            process=Process.sequential,  # 顺序执行
            verbose=True
        )
        
        # 执行任务
        result = crew.kickoff()
        
        return {
            "success": True,
            "result": result
        }

# 使用示例
if __name__ == "__main__":
    # 示例简历
    sample_resume = """
    姓名：张三
    学历：本科 - 计算机科学与技术
    工作经验：3年
    
    技能：
    - Python, FastAPI, Django
    - React, Vue.js
    - MySQL, Redis
    - Docker, K8s
    - AWS, 阿里云
    
    工作经历：
    1. ABC科技公司 - 后端工程师 (2021-2024)
       - 开发电商平台后端API，日活10万+
       - 优化数据库查询，性能提升50%
       - 带领3人小团队完成微服务改造
    
    2. XYZ创业公司 - 全栈工程师 (2020-2021)
       - 独立开发SaaS产品MVP
       - 实现用户增长从0到1000
    """
    
    # 创建求职助手
    hunter = JobHunterCrew(api_key="sk-884658c702be4fb28ea9fd6204908690")
    
    # 执行完整流程
    result = hunter.analyze_and_match(
        resume=sample_resume,
        target_position="Python 高级工程师"
    )
    
    print("\n" + "="*50)
    print("求职助手分析完成！")
    print("="*50)
    print(result["result"])
