"""
AI要約モジュール
Claude APIを使って、note記事をX(Twitter)投稿用に要約する
"""

import anthropic

import config

# Xの文字数制限（日本語は1文字=2カウント、URLは23文字固定）
# 実質的に日本語で約120文字 + URL分を確保
MAX_TWEET_CHARS = 120


def create_summary_prompt(article: dict) -> str:
    """要約用のプロンプトを生成する"""
    return f"""あなたはSNSマーケティングの専門家であり、福祉・介護分野にも深い知見を持っています。

以下のnote記事を、X（Twitter）の投稿用に要約してください。

## 要約のルール
1. 日本語で120文字以内（URLとハッシュタグは別で付けるので含めない）
2. 福祉の専門知識を活かしつつ、一般の人にも伝わるわかりやすい言葉を使う
3. ThreadsやXでインプレッション（表示回数）が取れるような書き方にする
4. 共感を呼ぶ問いかけや、意外性のある切り口を入れる
5. 絵文字は1〜2個まで控えめに使ってOK
6. 「〜って知ってますか？」「実は〜」「〜が大切なんです」のような引きのあるフレーズを使う
7. 最後に改行してハッシュタグを2〜3個つける（#福祉 #介護 など記事内容に合ったもの）

## 出力フォーマット
要約テキストのみを出力してください。余計な説明は不要です。
ハッシュタグは要約テキストの後に改行して記載してください。

## 記事情報
タイトル: {article['title']}
URL: {article['url']}
本文:
{article.get('body', article.get('summary', ''))[:2000]}
"""


def summarize_for_x(article: dict) -> str:
    """
    Claude APIを使って記事をX投稿用に要約する

    Args:
        article: 記事情報 {"title", "url", "body"/"summary"}

    Returns:
        X投稿用のテキスト（URL付き）
    """
    if not config.ANTHROPIC_API_KEY:
        print("エラー: ANTHROPIC_API_KEYが設定されていません。")
        print("テンプレート要約を使用します。")
        return _fallback_summary(article)

    print(f"記事を要約中: {article['title']}")

    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    prompt = create_summary_prompt(article)

    try:
        message = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )
        summary = message.content[0].text.strip()
    except anthropic.APIError as e:
        print(f"Claude APIエラー: {e}")
        print("テンプレート要約を使用します。")
        return _fallback_summary(article)

    # 記事URLを末尾に付加
    tweet_text = f"{summary}\n\n{article['url']}"

    print(f"要約完了:\n{tweet_text}")
    return tweet_text


def _fallback_summary(article: dict) -> str:
    """
    Claude APIが使えない場合のテンプレート要約
    """
    title = article["title"]
    url = article["url"]

    # タイトルが長い場合は短縮
    if len(title) > 80:
        title = title[:77] + "..."

    tweet_text = f"【新着記事】\n{title}\n\n#福祉 #介護 #note\n\n{url}"
    return tweet_text


if __name__ == "__main__":
    # テスト実行
    test_article = {
        "title": "テスト記事タイトル",
        "url": "https://note.com/right_tern1477/n/test",
        "body": "これはテスト用の記事本文です。福祉の現場で大切なことについて書いています。",
    }

    print("=" * 50)
    print("AI要約テスト")
    print("=" * 50)
    result = summarize_for_x(test_article)
    print(f"\n生成されたポスト:\n{result}")
