# note → X 自動投稿システム 設計書

## 全体アーキテクチャ

```
[note.com RSS] → [記事取得] → [AI要約(Claude)] → [X投稿(tweepy)] → [投稿済み記録]
     ↑                                                                    ↑
 feedparser                                                     posted_articles.json
```

## システム構成図

```
kinmu/
├── main.py               # メインスクリプト（エントリーポイント）
├── fetch_note.py          # note記事取得（RSS + スクレイピング）
├── summarize.py           # Claude APIでAI要約
├── post_x.py              # X(Twitter) API v2で自動投稿
├── config.py              # 環境変数・設定管理
├── .env                   # APIキー（※gitに含めない）
├── .env.example           # .envのテンプレート
├── requirements.txt       # 依存ライブラリ
├── posted_articles.json   # 投稿済み記事の記録（自動生成）
└── tasks/
    └── todo.md            # この設計書
```

## 各モジュールの役割

### 1. fetch_note.py（記事取得）
- noteのRSSフィード（https://note.com/right_tern1477/rss）をfeedparserで解析
- 最新記事のタイトル、URL、概要（description）を取得
- requests + BeautifulSoupで記事本文をスクレイピング（より良い要約のため）
- posted_articles.jsonで投稿済み記事を管理し、重複投稿を防止

### 2. summarize.py（AI要約）
- Anthropic Claude APIを使って記事を要約
- プロンプト設計：
  - 福祉の専門知識を活かした内容
  - SNSで共感・インプレッションが取れるスタイル
  - 280文字（X上限）に収まるよう調整（日本語は実質約140文字）
  - ハッシュタグの自動付与
  - 記事URLの自動付加

### 3. post_x.py（X投稿）
- Tweepy（X API v2対応）で自動投稿
- Free Tierで月1,500ツイートまで対応
- 投稿成功/失敗のログ出力

### 4. main.py（メインスクリプト）
- 全モジュールを統合した実行スクリプト
- --dry-run モード（投稿せずに要約結果だけ確認）
- --force モード（投稿済みでも再投稿）

### 5. config.py（設定管理）
- python-dotenvで.envファイルから環境変数を読み込み

## 必要な準備

### APIキーの取得
- [x] 設計完了
- [ ] X(Twitter) Developer Accountの作成とAPIキー取得
- [ ] Anthropic APIキーの取得（Claude API用）

### ライブラリインストール
```bash
pip install feedparser requests beautifulsoup4 anthropic tweepy python-dotenv
```

### スケジューリング設定
- Mac: launchdで毎日10時に実行
- Windows: タスクスケジューラで毎日10時に実行
- Linux: cronで毎日10時に実行

## 実装状況

- [ ] config.py
- [ ] fetch_note.py
- [ ] summarize.py
- [ ] post_x.py
- [ ] main.py
- [ ] .env.example
- [ ] requirements.txt
- [ ] 動作確認
