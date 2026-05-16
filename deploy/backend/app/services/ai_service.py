import json
from typing import Optional, Dict, Any
import asyncio
import aiohttp

from ..config import (
    OPENAI_API_KEY,
    OPENAI_API_BASE,
    OPENAI_MODEL,
    OPENAI_MAX_TOKENS,
    OPENAI_TEMPERATURE,
)


class AIService:
    def __init__(self):
        self.api_key = OPENAI_API_KEY
        self.api_base = OPENAI_API_BASE
        self.model = OPENAI_MODEL
        self.max_tokens = OPENAI_MAX_TOKENS
        self.temperature = OPENAI_TEMPERATURE

    def is_configured(self) -> bool:
        return bool(self.api_key)

    async def _call_openai(self, messages: list) -> Optional[str]:
        if not self.is_configured():
            return None

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        payload = {
            "model": self.model,
            "messages": messages,
            "max_tokens": self.max_tokens,
            "temperature": self.temperature,
        }

        try:
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.api_base}/chat/completions",
                    headers=headers,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=60),
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return data["choices"][0]["message"]["content"].strip()
                    else:
                        return None
        except Exception:
            return None

    async def evaluate_question(self, question: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        智能评价题目
        :param question: 题目数据，包含 stem, options, answer, explanation
        :return: 评价结果
        """
        if not self.is_configured():
            return None

        prompt = f"""
        请对以下题目进行智能评价：
        
        题目内容：{question.get('stem', '')}
        
        选项：
        {chr(10).join([f"- {opt}" for opt in question.get('options', [])])}
        
        答案：{question.get('answer', '')}
        
        解析：{question.get('explanation', '')}
        
        请从以下几个维度进行评价：
        1. 难度级别（简单/中等/困难）
        2. 知识点分类
        3. 题目质量评分（1-10分）
        4. 改进建议（如有）
        5. 适用人群
        
        请以JSON格式返回结果，格式如下：
        {{
            "difficulty": "难度级别",
            "knowledge_points": ["知识点1", "知识点2"],
            "quality_score": 分数,
            "suggestions": "改进建议",
            "target_audience": "适用人群"
        }}
        """

        messages = [
            {"role": "system", "content": "你是一个专业的教育评价助手，擅长分析和评价各类题目。"},
            {"role": "user", "content": prompt.strip()},
        ]

        response = await self._call_openai(messages)
        if response:
            try:
                return json.loads(response)
            except json.JSONDecodeError:
                return {
                    "difficulty": "未知",
                    "knowledge_points": [],
                    "quality_score": 5,
                    "suggestions": response,
                    "target_audience": "通用",
                }
        return None

    async def generate_explanation(self, question: Dict[str, Any]) -> Optional[str]:
        """
        为题目生成解析
        :param question: 题目数据
        :return: 解析内容
        """
        if not self.is_configured():
            return None

        prompt = f"""
        请为以下题目生成详细解析：
        
        题目：{question.get('stem', '')}
        
        选项：
        {chr(10).join([f"- {opt}" for opt in question.get('options', [])])}
        
        正确答案：{question.get('answer', '')}
        
        请提供清晰、易懂的解析，帮助学生理解解题思路和知识点。
        """

        messages = [
            {"role": "system", "content": "你是一个专业的学科教师，擅长讲解各类题目。"},
            {"role": "user", "content": prompt.strip()},
        ]

        return await self._call_openai(messages)

    async def analyze_stats(self, stats_data: Dict[str, Any]) -> Optional[str]:
        """
        分析学习统计数据并生成建议
        :param stats_data: 统计数据
        :return: 分析报告
        """
        if not self.is_configured():
            return None

        prompt = f"""
        请分析以下学习统计数据并给出简洁的学习建议（不超过300字）：
        
        总题数：{stats_data.get('total_questions', 0)}
        错题数：{stats_data.get('wrong_questions', 0)}
        已练习数：{stats_data.get('practiced_count', 0)}
        已掌握数：{stats_data.get('mastered_count', 0)}
        掌握度：{stats_data.get('mastery_percent', 0)}%
        连续答题：{stats_data.get('streak', 0)}天
        
        分类分布：
        {chr(10).join([f"- {item.get('label', '')}: {item.get('count', 0)}题" for item in stats_data.get('category_distribution', [])])}
        
        掌握度分布：
        {chr(10).join([f"- {item.get('label', '')}: {item.get('count', 0)}题" for item in stats_data.get('mastery_distribution', [])])}
        
        请用简洁的语言分析：
        1. 当前学习状态
        2. 优势和不足
        3. 具体改进建议
        
        注意：回复使用中文，格式清晰，不要使用markdown。
        """

        messages = [
            {"role": "system", "content": "你是一个专业的学习顾问，擅长分析学习数据并提供简洁实用的建议。回复不要超过300字。"},
            {"role": "user", "content": prompt.strip()},
        ]

        return await self._call_openai(messages)

    async def summarize_learning(self, question_history: list) -> Optional[str]:
        """
        总结学习历史并给出建议
        :param question_history: 题目历史列表
        :return: 总结报告
        """
        if not self.is_configured():
            return None

        if not question_history:
            return "暂无学习记录可分析。"

        prompt = f"""
        请分析以下学习历史记录并给出总结：
        
        最近学习的题目：
        {chr(10).join([f"{i+1}. {q.get('stem', '')[:50]}..." for i, q in enumerate(question_history[:10])])}
        
        请总结学习内容，指出学习重点，并给出下一步学习建议。
        """

        messages = [
            {"role": "system", "content": "你是一个专业的学习助手，擅长总结学习内容并提供建议。"},
            {"role": "user", "content": prompt.strip()},
        ]

        return await self._call_openai(messages)

    async def parse_ocr_text(self, ocr_text: str) -> Optional[dict]:
        """
        使用AI语义解析OCR识别出的文本，将题目拆分为题干/选项/答案/解析/题型。
        :param ocr_text: OCR识别出的原始文本
        :return: 解析后的结构化数据
        """
        if not self.is_configured() or not ocr_text:
            return None

        prompt = f"""
        请将以下OCR识别出的题目文本解析为结构化数据。
        
        原始文本:
        {ocr_text}
        
        请严格按照以下JSON格式返回（只返回JSON，不要额外文字）：
        {{
            "stem": "题干内容（去除题号前缀）",
            "options": ["A. 选项内容", "B. 选项内容", "C. 选项内容", "D. 选项内容"],
            "answer": "答案（如 A. 选项内容 或 A）",
            "explanation": "解析内容（如果有的话）",
            "question_type": "题型（single/multiple/judge/fill/essay）"
        }}
        
        规则说明：
        - stem: 题干，去除前面的题号（如"1."、"（1）"等）
        - options: 选项数组，如果是选择题才有，每个元素格式为"A. 内容"
        - answer: 正确答案，格式为"字母"或"字母. 内容"
        - explanation: 题目解析（可能有也可能没有）
        - question_type: single(单选)/multiple(多选)/judge(判断)/fill(填空)/essay(简答)
        
        如果文本中没有解析/答案/选项，对应的字段设为空字符串或空数组。
        """

        messages = [
            {"role": "system", "content": "你是一个专业的题目解析助手，擅长将OCR文本精确拆分为结构化数据。只返回JSON。"},
            {"role": "user", "content": prompt.strip()},
        ]

        response = await self._call_openai(messages)
        if response:
            try:
                json_start = response.find('{')
                json_end = response.rfind('}')
                if json_start >= 0 and json_end > json_start:
                    json_str = response[json_start:json_end + 1]
                    parsed = json.loads(json_str)
                    if parsed.get('stem') or parsed.get('options'):
                        return parsed
            except json.JSONDecodeError:
                pass
        return None
