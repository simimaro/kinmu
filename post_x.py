"""
X(Twitter)投稿モジュール
Tweepy (X API v2) を使ってポストを自動投稿する
"""

import tweepy

import config


def create_client() -> tweepy.Client:
    """Tweepy Clientを作成する（X API v2）"""
    if not all([
        config.X_API_KEY,
        config.X_API_SECRET,
        config.X_ACCESS_TOKEN,
        config.X_ACCESS_TOKEN_SECRET,
    ]):
        raise ValueError(
            "X APIの認証情報が不足しています。\n"
            ".envファイルに以下を設定してください:\n"
            "  X_API_KEY=...\n"
            "  X_API_SECRET=...\n"
            "  X_ACCESS_TOKEN=...\n"
            "  X_ACCESS_TOKEN_SECRET=..."
        )

    client = tweepy.Client(
        consumer_key=config.X_API_KEY,
        consumer_secret=config.X_API_SECRET,
        access_token=config.X_ACCESS_TOKEN,
        access_token_secret=config.X_ACCESS_TOKEN_SECRET,
    )
    return client


def post_to_x(tweet_text: str) -> dict:
    """
    Xにポストを投稿する

    Args:
        tweet_text: 投稿するテキスト

    Returns:
        投稿結果の辞書 {"success": bool, "tweet_id": str, "error": str}
    """
    print(f"Xに投稿中...")
    print(f"投稿内容:\n{tweet_text}\n")

    try:
        client = create_client()
        response = client.create_tweet(text=tweet_text)

        tweet_id = response.data["id"]
        tweet_url = f"https://x.com/i/web/status/{tweet_id}"

        print(f"投稿成功!")
        print(f"ツイートID: {tweet_id}")
        print(f"URL: {tweet_url}")

        return {"success": True, "tweet_id": tweet_id, "url": tweet_url, "error": ""}

    except tweepy.TweepyException as e:
        error_msg = str(e)
        print(f"投稿失敗: {error_msg}")

        # よくあるエラーのヒントを表示
        if "403" in error_msg:
            print("ヒント: アクセス権限が不足している可能性があります。")
            print("  X Developer Portalで「Read and Write」に設定し、キーを再生成してください。")
        elif "429" in error_msg:
            print("ヒント: レート制限に達しました。しばらく待ってから再実行してください。")
        elif "401" in error_msg:
            print("ヒント: 認証情報が正しくありません。.envファイルのキーを確認してください。")

        return {"success": False, "tweet_id": "", "url": "", "error": error_msg}


if __name__ == "__main__":
    # テスト実行（実際には投稿しない）
    print("=" * 50)
    print("X投稿テスト（dry-run）")
    print("=" * 50)

    test_text = "これはテスト投稿です。\n\n#テスト #福祉\n\nhttps://note.com/right_tern1477"

    print(f"投稿予定テキスト:\n{test_text}")
    print(f"\n※ 実際に投稿するには main.py を使用してください。")
