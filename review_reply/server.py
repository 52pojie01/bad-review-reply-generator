"""
Web服务
提供API接口和静态文件服务
"""

import json
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse

from .analyzer import analyze
from .reply_generator import generate_all_replies

# 静态文件目录
WEB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "web")


class ReviewHandler(SimpleHTTPRequestHandler):
    """差评回复服务处理器"""

    def __init__(self, *args, **kwargs):
        # 设置静态文件目录
        super().__init__(*args, directory=WEB_DIR, **kwargs)

    def do_OPTIONS(self):
        """处理CORS预检请求"""
        self.send_response(200)
        self._send_cors_headers()
        self.end_headers()

    def do_POST(self):
        """处理POST请求"""
        parsed_path = urlparse(self.path)

        if parsed_path.path == "/api/analyze":
            self._handle_analyze()
        elif parsed_path.path == "/api/generate":
            self._handle_generate()
        elif parsed_path.path == "/api/batch":
            self._handle_batch()
        else:
            self.send_error(404, "Not Found")

    def _send_cors_headers(self):
        """发送CORS头"""
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, data: dict, status: int = 200):
        """发送JSON响应"""
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self._send_cors_headers()
        self.end_headers()
        self.wfile.write(json.dumps(data, ensure_ascii=False).encode("utf-8"))

    def _read_body(self) -> dict:
        """读取请求体"""
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length == 0:
            return {}
        body = self.rfile.read(content_length)
        return json.loads(body.decode("utf-8"))

    def _handle_analyze(self):
        """处理分析请求"""
        try:
            data = self._read_body()
            text = data.get("text", "")

            if not text:
                self._send_json({"error": "请输入差评文本"}, 400)
                return

            result = analyze(text)
            self._send_json({"success": True, "data": result.to_dict()})
        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def _handle_generate(self):
        """处理生成请求"""
        try:
            data = self._read_body()
            text = data.get("text", "")
            platform = data.get("platform", "通用")
            min_length = data.get("min_length", 100)
            max_length = data.get("max_length", 200)

            if not text:
                self._send_json({"error": "请输入差评文本"}, 400)
                return

            analysis = analyze(text)
            replies = generate_all_replies(analysis, platform, min_length, max_length)

            self._send_json({
                "success": True,
                "data": {
                    "analysis": analysis.to_dict(),
                    "replies": replies,
                },
            })
        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def _handle_batch(self):
        """处理批量请求"""
        try:
            data = self._read_body()
            reviews = data.get("reviews", [])
            platform = data.get("platform", "通用")
            min_length = data.get("min_length", 100)
            max_length = data.get("max_length", 200)

            if not reviews:
                self._send_json({"error": "请提供差评列表"}, 400)
                return

            results = []
            for review_text in reviews:
                analysis = analyze(review_text)
                replies = generate_all_replies(analysis, platform, min_length, max_length)
                results.append({
                    "analysis": analysis.to_dict(),
                    "replies": replies,
                })

            self._send_json({"success": True, "data": results})
        except Exception as e:
            self._send_json({"error": str(e)}, 500)

    def log_message(self, format, *args):
        """自定义日志格式"""
        print(f"[ReviewServer] {args[0]}")


def run_server(port: int = 8080, host: str = "0.0.0.0"):
    """启动Web服务"""
    server_address = (host, port)
    httpd = HTTPServer(server_address, ReviewHandler)
    print(f"🚀 AI差评回复客服神器已启动")
    print(f"📍 访问地址: http://localhost:{port}")
    print(f"📍 API地址: http://localhost:{port}/api/")
    print(f"按 Ctrl+C 停止服务")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止")
        httpd.server_close()


if __name__ == "__main__":
    run_server()
