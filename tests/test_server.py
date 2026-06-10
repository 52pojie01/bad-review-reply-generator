"""
服务器API测试
"""

import json
import urllib.request
import urllib.error
import threading
import time

from review_reply.server import ReviewHandler
from http.server import HTTPServer


class TestServer:
    """服务器测试类"""

    @classmethod
    def setup_class(cls):
        """启动测试服务器"""
        cls.port = 18899  # 使用特殊端口避免冲突
        cls.server = HTTPServer(("127.0.0.1", cls.port), ReviewHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever)
        cls.thread.daemon = True
        cls.thread.start()
        time.sleep(0.5)  # 等待服务器启动

    @classmethod
    def teardown_class(cls):
        """停止测试服务器"""
        cls.server.shutdown()

    def _post(self, path: str, data: dict) -> dict:
        """发送POST请求"""
        url = f"http://127.0.0.1:{self.port}{path}"
        body = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req) as resp:
            return json.loads(resp.read().decode("utf-8"))

    def test_analyze_endpoint(self):
        """测试分析API端点"""
        result = self._post("/api/analyze", {"text": "菜太咸了，不好吃"})
        assert result["success"] is True
        data = result["data"]
        assert "sentiment_score" in data
        assert "sentiment_label" in data
        assert "category" in data
        assert "keywords" in data

    def test_generate_endpoint(self):
        """测试生成API端点"""
        result = self._post("/api/generate", {"text": "服务态度差"})
        assert result["success"] is True
        data = result["data"]
        assert "analysis" in data
        assert "replies" in data
        assert "sincere" in data["replies"]
        assert "professional" in data["replies"]
        assert "humorous" in data["replies"]

    def test_batch_endpoint(self):
        """测试批量API端点"""
        result = self._post("/api/batch", {
            "reviews": ["菜太咸了", "服务态度差"],
            "platform": "美团",
        })
        assert result["success"] is True
        data = result["data"]
        assert len(data) == 2
        for item in data:
            assert "analysis" in item
            assert "replies" in item

    def test_analyze_empty_text(self):
        """测试空文本"""
        try:
            result = self._post("/api/analyze", {"text": ""})
            assert "error" in result
        except urllib.error.HTTPError as e:
            assert e.code == 400

    def test_generate_with_platform(self):
        """测试带平台参数的生成"""
        result = self._post("/api/generate", {
            "text": "配送太慢了",
            "platform": "美团",
        })
        assert result["success"] is True
        assert "美团" in result["data"]["replies"]["sincere"]

    def test_response_format(self):
        """测试响应格式"""
        result = self._post("/api/analyze", {"text": "测试差评"})
        assert isinstance(result, dict)
        assert "success" in result
        assert result["success"] is True
        assert "data" in result
