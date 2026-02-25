"""
note → X 自動投稿 メインスクリプト

使い方:
  python main.py              # 未投稿の最新記事を1件、Xに投稿
  python main.py --dry-run    # 投稿せずに要約結果だけ確認（テスト用）
  python main.py --force      # 投稿済みでも最新記事を再投稿
  python main.py --count 3    # 未投稿の最新3件を投稿
"""

import argparse
import sys
from datetime import datetime

from fetch_note import fetch_latest_articles, fetch_article_body, get_unposted_articles, save_posted_article
from summarize import summarize_for_x
from post_x import post_to_x


def main():
    parser = argparse.ArgumentParser(
        description="noteの最新記事をX(Twitter)に自動投稿するツール"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="投稿せずに要約結果だけ確認する（テスト用）",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="投稿済みの記事でも再投稿する",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=1,
        help="投稿する記事数（デフォルト: 1）",
    )
    args = parser.parse_args()

    print("=" * 60)
    print(f"  note → X 自動投稿ツール")
    print(f"  実行日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  モード: {'テスト（dry-run）' if args.dry_run else '本番'}")
    print("=" * 60)

    # ステップ1: 記事を取得
    print("\n[ステップ1] note記事を取得中...")
    if args.force:
        articles = fetch_latest_articles(count=args.count)
        for article in articles:
            body = fetch_article_body(article["url"])
            article["body"] = body if body else article["summary"]
    else:
        articles = get_unposted_articles(count=args.count)

    if not articles:
        print("\n新しい記事はありません。処理を終了します。")
        return

    # ステップ2 & 3: 各記事を要約して投稿
    success_count = 0
    for i, article in enumerate(articles, 1):
        print(f"\n{'─' * 40}")
        print(f"[記事 {i}/{len(articles)}] {article['title']}")
        print(f"{'─' * 40}")

        # ステップ2: AI要約
        print(f"\n[ステップ2] AI要約を生成中...")
        tweet_text = summarize_for_x(article)

        if args.dry_run:
            print(f"\n--- dry-run: 以下の内容がXに投稿されます ---")
            print(tweet_text)
            print(f"--- dry-run ここまで ---")
            success_count += 1
            continue

        # ステップ3: Xに投稿
        print(f"\n[ステップ3] Xに投稿中...")
        result = post_to_x(tweet_text)

        if result["success"]:
            save_posted_article(article["url"])
            success_count += 1
            print(f"記事を投稿済みとして記録しました。")
        else:
            print(f"投稿に失敗しました。次の記事に進みます。")

    # 結果サマリー
    print(f"\n{'=' * 60}")
    print(f"  処理完了: {success_count}/{len(articles)}件 {'確認' if args.dry_run else '投稿'}成功")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    main()
