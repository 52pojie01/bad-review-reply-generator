"""
回复生成器
根据差评分析结果生成3种风格的回复
"""

import json
import os
import random
from typing import Optional

from .analyzer import AnalysisResult

# 模板目录
TEMPLATES_DIR = os.path.join(os.path.dirname(__file__), "templates")

# 各诉求类型的回复策略
CATEGORY_STRATEGIES = {
    "菜品": {
        "acknowledge": "您说的菜品问题我们非常重视",
        "action": "我们的厨师团队已经对菜品进行了全面检查和改良",
        "compensation": "下次到店我们将赠送特色菜品一份",
        "explanation": "我们一直坚持使用新鲜食材，但可能在制作过程中出现了疏忽",
        "solution": "我们已经加强了厨师培训和出品检查流程",
        "invitation": "诚挚邀请您再次光临品尝我们的改进",
        "self_mock": "厨师",
        "resolve": "我们的大厨已经立下军令状，保证下次出品完美",
        "promise": "品尝到让您赞不绝口的美味",
        "punishment": "亲自下厨给您做一桌",
    },
    "服务": {
        "acknowledge": "服务不到位是我们最大的失误",
        "action": "我们已经对全体员工进行了服务培训",
        "compensation": "下次到店您将享受VIP级别的服务体验",
        "explanation": "我们一直致力于提供优质服务，但这次确实做得不够好",
        "solution": "我们已经加强了员工服务培训和考核机制",
        "invitation": "期待您再次体验我们焕然一新的服务",
        "self_mock": "服务",
        "resolve": "我们的服务员已经集体加练微笑和礼仪了",
        "promise": "享受到宾至如归的服务",
        "punishment": "亲自给您端茶倒水一整天",
    },
    "配送": {
        "acknowledge": "配送问题给您带来了不便，深表歉意",
        "action": "我们已经与配送团队沟通，优化了配送流程",
        "compensation": "下次下单我们将为您减免配送费",
        "explanation": "配送过程中可能出现了一些意外情况",
        "solution": "我们已经优化了包装和配送路线，确保更快更安全送达",
        "invitation": "期待您再次下单，体验我们的改进",
        "self_mock": "配送",
        "resolve": "我们的骑手小哥们已经换上了风火轮",
        "promise": "风驰电掣般送到您手上",
        "punishment": "亲自跑腿给您送餐",
    },
    "环境": {
        "acknowledge": "环境体验不佳我们深感抱歉",
        "action": "我们已经对店面进行了全面的清洁和整改",
        "compensation": "下次到店我们将为您安排最佳位置",
        "explanation": "我们一直努力维护良好的就餐环境，但可能在高峰期有所疏忽",
        "solution": "我们已经加强了卫生管理和环境维护频次",
        "invitation": "欢迎再次光临，体验我们焕然一新的环境",
        "self_mock": "环境",
        "resolve": "我们已经把店里打扫得一尘不染了",
        "promise": "在舒适优雅的环境中享用美食",
        "punishment": "亲自打扫卫生三天",
    },
    "其他": {
        "acknowledge": "感谢您指出我们的不足",
        "action": "我们已经对相关问题进行了全面排查",
        "compensation": "下次到店我们将为您提供特别优惠",
        "explanation": "我们会认真对待每一位顾客的反馈",
        "solution": "我们已经制定了针对性的改进方案",
        "invitation": "期待您再次光临，感受我们的用心",
        "self_mock": "服务",
        "resolve": "我们已经全员动员，誓要让每位顾客满意",
        "promise": "体验到我们的用心和改变",
        "punishment": "请全店反思",
    },
}

# 平台前缀
PLATFORM_PREFIXES = {
    "美团": "【美团商家回复】",
    "淘宝": "【淘宝商家回复】",
    "大众点评": "【商家回复】",
    "通用": "",
}


def load_template(style: str) -> list:
    """加载回复模板"""
    filename = f"{style}.json"
    filepath = os.path.join(TEMPLATES_DIR, filename)

    if not os.path.exists(filepath):
        raise FileNotFoundError(f"模板文件不存在: {filepath}")

    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def get_strategy(analysis: AnalysisResult) -> dict:
    """根据分析结果获取回复策略"""
    category = analysis.category
    return CATEGORY_STRATEGIES.get(category, CATEGORY_STRATEGIES["其他"])


def fill_template(template: dict, strategy: dict, min_length: int = 100, max_length: int = 200) -> str:
    """填充模板"""
    result = template["template"]

    for placeholder in template.get("placeholders", []):
        value = strategy.get(placeholder, "")
        result = result.replace(f"{{{placeholder}}}", value)

    # 控制长度
    if len(result) > max_length:
        # 尝试截断到最后一个句号
        truncated = result[:max_length]
        last_period = max(truncated.rfind("。"), truncated.rfind("！"), truncated.rfind("？"))
        if last_period > max_length * 0.6:
            result = truncated[:last_period + 1]
        else:
            result = truncated + "..."

    return result


def generate_reply(
    analysis: AnalysisResult,
    style: str = "sincere",
    platform: str = "通用",
    min_length: int = 100,
    max_length: int = 200,
) -> str:
    """
    生成单条回复

    Args:
        analysis: 差评分析结果
        style: 回复风格 (sincere/professional/humorous)
        platform: 平台 (美团/淘宝/大众点评/通用)
        min_length: 最小字数
        max_length: 最大字数

    Returns:
        str: 生成的回复
    """
    templates = load_template(style)
    strategy = get_strategy(analysis)

    # 随机选择一个模板
    template = random.choice(templates)

    reply = fill_template(template, strategy, min_length, max_length)

    # 添加平台前缀
    prefix = PLATFORM_PREFIXES.get(platform, "")
    if prefix:
        reply = f"{prefix}{reply}"

    return reply


def generate_all_replies(
    analysis: AnalysisResult,
    platform: str = "通用",
    min_length: int = 100,
    max_length: int = 200,
) -> dict:
    """
    生成所有风格的回复

    Args:
        analysis: 差评分析结果
        platform: 平台选择
        min_length: 最小字数
        max_length: 最大字数

    Returns:
        dict: 包含3种风格回复的字典
    """
    result = {}
    for style in ["sincere", "professional", "humorous"]:
        result[style] = generate_reply(analysis, style, platform, min_length, max_length)
    return result


def generate_with_ai(
    analysis: AnalysisResult,
    api_key: str,
    provider: str = "deepseek",
    style: str = "sincere",
) -> str:
    """
    使用AI生成回复（预留接口）

    Args:
        analysis: 差评分析结果
        api_key: API密钥
        provider: AI提供商 (deepseek/openai)
        style: 回复风格

    Returns:
        str: AI生成的回复
    """
    # TODO: 实现AI回复生成
    # 这里留好接口，未来可以接入 DeepSeek 或 OpenAI API
    return generate_reply(analysis, style)
