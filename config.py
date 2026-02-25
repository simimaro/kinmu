"""
設定管理モジュール
.envファイルからAPIキーなどの環境変数を読み込む
"""

import os
import sys
from dotenv import load_dotenv

# .envファイルを読み込む
load_dotenv()


def get_env(key: str, required: bool = True) -> str:
    """環境変数を取得する。必須の場合、未設定ならエラー終了。"""
    value = os.getenv(key, "")
    if required and not value:
        print(f"エラー: 環境変数 '{key}' が設定されていません。")
        print(f".envファイルに {key}=xxxxx を追加してください。")
        sys.exit(1)
    return value


# ===== note設定 =====
NOTE_USERNAME = "right_tern1477"
NOTE_RSS_URL = f"https://note.com/{NOTE_USERNAME}/rss"

# ===== Anthropic (Claude) API設定 =====
ANTHROPIC_API_KEY = get_env("ANTHROPIC_API_KEY", required=False)

# ===== X (Twitter) API設定 =====
X_API_KEY = get_env("X_API_KEY", required=False)
X_API_SECRET = get_env("X_API_SECRET", required=False)
X_ACCESS_TOKEN = get_env("X_ACCESS_TOKEN", required=False)
X_ACCESS_TOKEN_SECRET = get_env("X_ACCESS_TOKEN_SECRET", required=False)

# ===== ファイルパス =====
POSTED_ARTICLES_FILE = os.path.join(os.path.dirname(__file__), "posted_articles.json")
