from langchain_community.chat_models import ChatTongyi
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List
import os

class ResumeAnalysis(BaseModel):
    skills: List[str] = Field(description="技能列表")
    experience_years: int = Field(description="工作年限")
    education: str = Field(description="学历")
    strengths: List[str] = Field(description="核心优势")
    target_roles: List[str] = Field(description="适合的岗位")
    salary_range: str = Field(description="薪资范围估算")

class ResumeAnalyzer:
    """简历分析 Agent - 提取关键信息"""
    def __init__(self, api_key: str = None):
        self.llm = ChatTongyi(
            model="qwen-plus",
            dashscope_api_key=api_key or os.getenv("DASHSCOPE_API_KEY"),
            temperature=0.3
        )
        self.parser = PydanticOutputParser(pydantic_object=ResumeAnalysis)
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """你是专业的简历分析师。

{format_instructions}

分析要求：
1. 提取所有技能（技术栈、软技能）
2. 计算工作年限
3. 总结核心竞争力
4. 推荐适合的岗位类型
5. 估算市场薪资范围"""),
            ("user", "简历内容：\n{resume}")
        ])
        
        self.chain = self.prompt | self.llm | self.parser
    
    def analyze(self, resume: str) -> ResumeAnalysis:
        return self.chain.invoke({
            "format_instructions": self.parser.get_format_instructions(),
            "resume": resume
        })
