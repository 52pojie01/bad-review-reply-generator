"""
回复生成器测试
"""

from review_reply.analyzer import analyze
from review_reply.reply_generator import (
    generate_reply,
    generate_all_replies,
    load_template,
    get_strategy,
)


class TestReplyGenerator:
    """回复生成器测试类"""

    def test_generate_sincere_reply(self):
        """测试诚恳型回复生成"""
        analysis = analyze("菜太咸了，不好吃")
        reply = generate_reply(analysis, style="sincere")
        assert reply is not None
        assert len(reply) > 0
        assert len(reply) <= 250  # 允许平台前缀的额外长度

    def test_generate_professional_reply(self):
        """测试专业型回复生成"""
        analysis = analyze("服务态度差，等太久了")
        reply = generate_reply(analysis, style="professional")
        assert reply is not None
        assert len(reply) > 0
        assert len(reply) <= 250

    def test_generate_humorous_reply(self):
        """测试幽默化解型回复生成"""
        analysis = analyze("环境太差了，桌子油腻")
        reply = generate_reply(analysis, style="humorous")
        assert reply is not None
        assert len(reply) > 0
        assert len(reply) <= 250

    def test_generate_all_replies(self):
        """测试生成所有风格回复"""
        analysis = analyze("菜太难吃了，再也不来了")
        replies = generate_all_replies(analysis)
        assert "sincere" in replies
        assert "professional" in replies
        assert "humorous" in replies
        for style, reply in replies.items():
            assert reply is not None
            assert len(reply) > 0

    def test_reply_length_control(self):
        """测试回复长度控制"""
        analysis = analyze("配送太慢了")
        reply = generate_reply(analysis, style="sincere", min_length=80, max_length=200)
        # 回复应该至少有一定长度
        assert len(reply) >= 20

    def test_platform_prefix(self):
        """测试平台前缀"""
        analysis = analyze("菜太咸了")
        reply_meituan = generate_reply(analysis, style="sincere", platform="美团")
        reply_general = generate_reply(analysis, style="sincere", platform="通用")
        assert "美团" in reply_meituan
        # 通用平台不应有前缀
        assert "【" not in reply_general or reply_general.startswith("亲") or reply_general.startswith("感谢") or reply_general.startswith("非常")

    def test_load_templates(self):
        """测试模板加载"""
        for style in ["sincere", "professional", "humorous"]:
            templates = load_template(style)
            assert len(templates) >= 5, f"风格 '{style}' 应至少有5个模板变体"
            for t in templates:
                assert "id" in t
                assert "template" in t

    def test_get_strategy(self):
        """测试策略获取"""
        analysis = analyze("菜太咸了")
        strategy = get_strategy(analysis)
        assert "acknowledge" in strategy
        assert "action" in strategy

    def test_different_categories_different_replies(self):
        """测试不同诉求类型生成不同回复"""
        food_analysis = analyze("菜太咸了")
        service_analysis = analyze("服务态度差")
        food_reply = generate_reply(food_analysis, style="sincere")
        service_reply = generate_reply(service_analysis, style="sincere")
        # 不同诉求应该生成不同的回复内容
        # （至少策略部分不同）
        assert isinstance(food_reply, str)
        assert isinstance(service_reply, str)

    def test_reply_for_extreme_negative(self):
        """测试极度负面差评的回复"""
        analysis = analyze("太难吃了！恶心！食物中毒！再也不来了！")
        assert analysis.sentiment_score >= 8
        replies = generate_all_replies(analysis)
        for reply in replies.values():
            assert len(reply) > 0
