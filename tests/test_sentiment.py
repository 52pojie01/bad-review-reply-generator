"""
情绪词库测试
"""

from review_reply.sentiment import get_negative_words, get_positive_words, get_category_keywords


class TestSentiment:
    """情绪词库测试类"""

    def test_negative_words_not_empty(self):
        """测试负面词库非空"""
        words = get_negative_words()
        assert len(words) > 0, "负面词库不应为空"

    def test_positive_words_not_empty(self):
        """测试正面词库非空"""
        words = get_positive_words()
        assert len(words) > 0, "正面词库不应为空"

    def test_category_keywords_not_empty(self):
        """测试分类词库非空"""
        categories = get_category_keywords()
        assert len(categories) > 0, "分类词库不应为空"
        for cat, keywords in categories.items():
            assert len(keywords) > 0, f"分类 '{cat}' 的关键词不应为空"

    def test_negative_words_have_weights(self):
        """测试负面词都有权重"""
        words = get_negative_words()
        for word, weight in words.items():
            assert isinstance(weight, (int, float)), f"词汇 '{word}' 的权重应为数字"
            assert 1 <= weight <= 10, f"词汇 '{word}' 的权重应在1-10之间"

    def test_positive_words_have_negative_weights(self):
        """测试正面词都有负权重"""
        words = get_positive_words()
        for word, weight in words.items():
            assert weight < 0, f"正面词汇 '{word}' 的权重应为负数"

    def test_category_keywords_hit(self):
        """测试关键词命中"""
        categories = get_category_keywords()
        assert "菜品" in categories
        assert "服务" in categories
        assert "配送" in categories
        assert "环境" in categories
        # 检查具体关键词
        assert "咸" in categories["菜品"]
        assert "态度" in categories["服务"]
        assert "配送" in categories["配送"]
        assert "卫生" in categories["环境"]

    def test_words_are_copies(self):
        """测试返回的是副本，修改不影响原词库"""
        words1 = get_negative_words()
        words1["测试词"] = 10
        words2 = get_negative_words()
        assert "测试词" not in words2
