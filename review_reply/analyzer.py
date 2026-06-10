"""
差评分析器
分析差评文本的情绪强度、核心诉求和关键词
"""

import re
from typing import Optional

from .sentiment import get_negative_words, get_positive_words, get_category_keywords


class AnalysisResult:
    """差评分析结果"""

    def __init__(
        self,
        text: str,
        sentiment_score: int,
        sentiment_label: str,
        category: str,
        keywords: list,
        needs_ai: bool = False,
    ):
        self.text = text
        self.sentiment_score = sentiment_score
        self.sentiment_label = sentiment_label
        self.category = category
        self.keywords = keywords
        self.needs_ai = needs_ai

    def to_dict(self) -> dict:
        return {
            "text": self.text,
            "sentiment_score": self.sentiment_score,
            "sentiment_label": self.sentiment_label,
            "category": self.category,
            "keywords": self.keywords,
            "needs_ai": self.needs_ai,
        }


def analyze_sentiment(text: str) -> int:
    """
    分析文本情绪强度（1-10）
    1-3: 轻微不满  4-6: 明显不满  7-8: 非常不满  9-10: 极度愤怒
    """
    negative_words = get_negative_words()
    positive_words = get_positive_words()

    score = 4  # 基础分（中性偏轻微负面）

    # 匹配负面词汇
    for word, weight in negative_words.items():
        if word in text:
            score += weight * 0.5

    # 匹配正面词汇（降低情绪强度）
    for word, weight in positive_words.items():
        if word in text:
            score += weight * 0.3  # weight 是负数

    # 叹号增加情绪强度
    exclamation_count = text.count("！") + text.count("!")
    score += min(exclamation_count, 3) * 0.5

    # 问号增加情绪强度
    question_count = text.count("？") + text.count("?")
    score += min(question_count, 3) * 0.3

    # 限制在 1-10 范围
    score = max(1, min(10, round(score)))
    return score


def get_sentiment_label(score: int) -> str:
    """获取情绪标签"""
    if score <= 2:
        return "轻微不满"
    elif score <= 4:
        return "有些失望"
    elif score <= 6:
        return "明显不满"
    elif score <= 8:
        return "非常不满"
    else:
        return "极度愤怒"


def classify_category(text: str) -> str:
    """分类核心诉求"""
    category_keywords = get_category_keywords()
    scores = {}

    for category, keywords in category_keywords.items():
        score = 0
        for keyword in keywords:
            if keyword in text:
                score += 1
        scores[category] = score

    if not scores or max(scores.values()) == 0:
        return "其他"

    return max(scores, key=scores.get)


def extract_keywords(text: str) -> list:
    """提取关键词"""
    all_keywords = set()

    # 从所有词库中提取匹配的关键词
    negative_words = get_negative_words()
    category_keywords = get_category_keywords()

    for word in negative_words:
        if word in text:
            all_keywords.add(word)

    for category, keywords in category_keywords.items():
        for keyword in keywords:
            if keyword in text:
                all_keywords.add(keyword)

    # 限制关键词数量
    return list(all_keywords)[:10]


def analyze(text: str, ai_api_key: Optional[str] = None) -> AnalysisResult:
    """
    分析差评文本

    Args:
        text: 差评文本
        ai_api_key: AI API密钥（可选，用于增强分析）

    Returns:
        AnalysisResult: 分析结果
    """
    # 使用规则引擎分析
    sentiment_score = analyze_sentiment(text)
    sentiment_label = get_sentiment_label(sentiment_score)
    category = classify_category(text)
    keywords = extract_keywords(text)

    # 判断是否需要AI增强
    needs_ai = sentiment_score >= 7 or len(keywords) < 2

    return AnalysisResult(
        text=text,
        sentiment_score=sentiment_score,
        sentiment_label=sentiment_label,
        category=category,
        keywords=keywords,
        needs_ai=needs_ai and ai_api_key is not None,
    )


def analyze_with_ai(text: str, api_key: str, provider: str = "deepseek") -> AnalysisResult:
    """
    使用AI增强分析（预留接口）

    Args:
        text: 差评文本
        api_key: API密钥
        provider: AI提供商 (deepseek/openai)

    Returns:
        AnalysisResult: 分析结果
    """
    # TODO: 实现AI增强分析
    # 这里留好接口，未来可以接入 DeepSeek 或 OpenAI API
    result = analyze(text, ai_api_key=api_key)
    result.needs_ai = True
    return result
