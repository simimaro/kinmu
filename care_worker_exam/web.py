#!/usr/bin/env python3
"""介護福祉士試験対策ツール - Webサーバー"""

import json
import os
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).parent
QUESTIONS_FILE = BASE_DIR / "questions.json"
HISTORY_FILE = BASE_DIR / "history.json"
STATIC_DIR = BASE_DIR / "static"


def load_questions():
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def load_history():
    if HISTORY_FILE.exists():
        with open(HISTORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"sessions": [], "wrong_questions": {}}


def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(history, f, ensure_ascii=False, indent=2)


class AppHandler(SimpleHTTPRequestHandler):
    """API エンドポイントと静的ファイル配信を行うハンドラー"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/api/questions":
            self._json_response(load_questions())
        elif path == "/api/history":
            self._json_response(load_history())
        elif path == "/" or path == "":
            self.path = "/index.html"
            super().do_GET()
        else:
            super().do_GET()

    def do_POST(self):
        path = urlparse(self.path).path

        if path == "/api/history":
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            data = json.loads(body.decode("utf-8"))
            save_history(data)
            self._json_response({"status": "ok"})
        elif path == "/api/history/reset":
            history = load_history()
            history["wrong_questions"] = {}
            save_history(history)
            self._json_response({"status": "ok"})
        else:
            self.send_error(404)

    def _json_response(self, data, status=200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        # アクセスログを簡潔に
        pass


def main():
    port = int(os.environ.get("PORT", 8000))
    server = HTTPServer(("0.0.0.0", port), AppHandler)
    print("=" * 50)
    print("  介護福祉士試験対策ツール")
    print("=" * 50)
    print()
    print(f"  ブラウザで以下を開いてください:")
    print(f"  → http://localhost:{port}")
    print()
    print("  終了するには Ctrl+C を押してください")
    print()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nサーバーを停止しました。")
        server.server_close()


if __name__ == "__main__":
    main()
