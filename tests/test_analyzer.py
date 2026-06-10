"""
分析器测试
"""

from review_reply.analyzer import analyze, analyze_sentiment, classify_category, extract_keywords


class TestAnalyzer:
    """分析器测试类"""

    def test_negative_review_analysis(self):
        """测试明确差评的分析结果"""
        result = analyze("菜太难吃了，服务态度极差，再也不来了！")
        assert result.sentiment_score >= 6, f"差评情绪分数应>=6，实际为{result.sentiment_score}"
        assert result.sentiment_label in ["明显不满", "非常不满", "极度愤怒"]
        assert result.category in ["菜品", "服务"]
        assert len(result.keywords) > 0

    def test_positive_review_analysis(self):
        """测试正面评价的分析结果"""
        result = analyze("非常好吃，推荐！")
        assert result.sentiment_score <= 5, f"好评情绪分数应<=5，实际为{result.sentiment_score}"

    def test_neutral_review_analysis(self):
        """测试中性评价的分析结果"""
        result = analyze("还行吧，一般般")
        assert 1 <= result.sentiment_score <= 6, f"中性评价情绪分数应在1-6，实际为{result.sentiment_score}"

    def test_sentiment_score_range(self):
        """测试情绪分数范围"""
        for text in ["好吃", "一般", "难吃", "太难吃了恶心食物中毒"]:
            score = analyze_sentiment(text)
            assert 1 <= score <= 10, f"情绪分数应在1-10之间，实际为{score}"

    def test_category_classification(self):
        """测试诉求分类"""
        assert classify_category("菜太咸了") == "菜品"
        assert classify_category("服务态度太差了") == "服务"
        assert classify_category("配送太慢了，外卖凉了") == "配送"
        assert classify_category("环境太脏了，桌子油腻") == "环境"

    def test_keyword_extraction(self):
        """测试关键词提取"""
        keywords = extract_keywords("菜太咸了，服务态度差")
        assert len(keywords) > 0
        assert "太咸" in keywords or "咸" in keywords or "态度" in keywords

    def test_analysis_result_to_dict(self):
        """测试分析结果转换为字典"""
        result = analyze("测试差评")
        d = result.to_dict()
        assert "text" in d
        assert "sentiment_score" in d
        assert "sentiment_label" in d
        assert "category" in d
        assert "keywords" in d

    def test_exclamation_increases_intensity(self):
        """测试叹号增加情绪强度"""
        score1 = analyze_sentiment("不好吃")
        score2 = analyze_sentiment("不好吃！！！")
        assert score2 >= score1

    def test_food_quality_review(self):
        """测试菜品质量相关差评"""
        result = analyze("菜里有虫子，太恶心了！")
        assert result.category == "菜品"
        assert result.sentiment_score >= 6

    def test_delivery_review(self):
        """测试配送相关差评"""
        result = analyze("等了一个小时外卖才到，都凉了")
        assert result.category == "配送"
