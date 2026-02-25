"""
note記事取得モジュール
RSSフィードから最新記事を取得し、本文をスクレイピングする
"""

import json
import os
import time

import feedparser
import requests
from bs4 import BeautifulSoup

import config


def load_posted_articles() -> list[str]:
    """投稿済み記事のURL一覧を読み込む"""
    if not os.path.exists(config.POSTED_ARTICLES_FILE):
        return []
    with open(config.POSTED_ARTICLES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_posted_article(article_url: str):
    """投稿済み記事のURLを保存する"""
    posted = load_posted_articles()
    if article_url not in posted:
        posted.append(article_url)
    with open(config.POSTED_ARTICLES_FILE, "w", encoding="utf-8") as f:
        json.dump(posted, f, ensure_ascii=False, indent=2)


def fetch_latest_articles(count: int = 5) -> list[dict]:
    """
    noteのRSSフィードから最新記事を取得する

    Args:
        count: 取得する記事数（デフォルト5件）

    Returns:
        記事情報のリスト [{"title": ..., "url": ..., "summary": ..., "published": ...}]
    """
    print(f"RSSフィードを取得中: {config.NOTE_RSS_URL}")
    feed = feedparser.parse(config.NOTE_RSS_URL)

    if feed.bozo:
        print(f"警告: RSSフィードの解析でエラーが発生しました: {feed.bozo_exception}")

    articles = []
    for entry in feed.entries[:count]:
        article = {
            "title": entry.get("title", ""),
            "url": entry.get("link", ""),
            "summary": entry.get("summary", ""),
            "published": entry.get("published", ""),
        }
        articles.append(article)
        print(f"  取得: {article['title']}")

    print(f"{len(articles)}件の記事を取得しました。")
    return articles


def fetch_article_body(article_url: str) -> str:
    """
    note記事ページから本文を取得する（スクレイピング）

    Args:
        article_url: 記事のURL

    Returns:
        記事本文のテキスト
    """
    print(f"記事本文を取得中: {article_url}")
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; NoteToX/1.0; personal use)"
    }

    try:
        response = requests.get(article_url, headers=headers, timeout=15)
        response.raise_for_status()
    except requests.RequestException as e:
        print(f"  記事の取得に失敗しました: {e}")
        return ""

    soup = BeautifulSoup(response.text, "html.parser")

    # noteの記事本文を取得（複数のセレクタを試行）
    body_text = ""
    selectors = [
        "div.note-common-styles__textnote-body",
        "div[class*='note-body']",
        "article",
        "div.p-article__body",
    ]

    for selector in selectors:
        element = soup.select_one(selector)
        if element:
            body_text = element.get_text(separator="\n", strip=True)
            break

    if not body_text:
        # セレクタで見つからない場合、metaタグのdescriptionを使用
        meta_desc = soup.find("meta", attrs={"name": "description"})
        if meta_desc:
            body_text = meta_desc.get("content", "")

    # サーバーに負荷をかけないよう待機
    time.sleep(1)

    if body_text:
        print(f"  本文を取得しました（{len(body_text)}文字）")
    else:
        print("  本文の取得に失敗しました。RSSの概要を使用します。")

    return body_text


def get_unposted_articles(count: int = 1) -> list[dict]:
    """
    まだ投稿していない最新記事を取得する

    Args:
        count: 取得する未投稿記事数

    Returns:
        未投稿の記事情報リスト（本文付き）
    """
    posted = load_posted_articles()
    all_articles = fetch_latest_articles(count=10)

    unposted = []
    for article in all_articles:
        if article["url"] not in posted:
            # 本文を取得（RSS概要だけでは不十分な場合）
            body = fetch_article_body(article["url"])
            article["body"] = body if body else article["summary"]
            unposted.append(article)
            if len(unposted) >= count:
                break

    print(f"未投稿の記事: {len(unposted)}件")
    return unposted


if __name__ == "__main__":
    # テスト実行：最新記事を表示
    print("=" * 50)
    print("note記事取得テスト")
    print("=" * 50)
    articles = get_unposted_articles(count=1)
    for article in articles:
        print(f"\nタイトル: {article['title']}")
        print(f"URL: {article['url']}")
        print(f"公開日: {article['published']}")
        print(f"本文（先頭200文字）: {article['body'][:200]}...")
