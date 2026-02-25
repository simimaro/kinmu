---
name: note-to-x
description: noteの記事を読み込み、要約してX（Twitter）に自動投稿するスキル
version: 1.0.0
author: simimaro
metadata:
  openclaw:
    requires:
      env:
        - NOTE_USERNAME
        - OPENTWEET_API_KEY
      bins:
        - curl
        - jq
    primaryEnv: OPENTWEET_API_KEY
    emoji: "📝"
    homepage: https://github.com/simimaro/kinmu
---

# note → X 自動投稿スキル

noteの記事をRSSフィードから取得し、AIが要約・最適化したポストをX（Twitter）に自動投稿します。

## いつ使うか

以下のようなリクエストを受けたとき、このスキルを起動してください。

- 「noteの記事をXに投稿して」
- 「noteの最新記事をツイートして」
- 「noteからXに自動投稿して」
- 「note記事の宣伝ツイートを作って」
- 「noteの記事を拡散して」

## 前提条件

### 環境変数

| 変数名 | 説明 |
|--------|------|
| `NOTE_USERNAME` | noteのユーザー名（例: `simimaro`） |
| `OPENTWEET_API_KEY` | OpenTweet APIキー（X投稿用） |

### セットアップ

```bash
# 1. OpenTweetのAPIキーを取得（https://opentweet.io）
export OPENTWEET_API_KEY="ot_your_key_here"

# 2. noteのユーザー名を設定
export NOTE_USERNAME="your_note_username"

# 3. twclawをインストール（未導入の場合）
clawhub install opentweet/x-poster
```

## 処理フロー

### ステップ1: noteのRSSフィードを取得

noteのRSSフィードURLは以下の形式です:

```
https://note.com/{NOTE_USERNAME}/rss
```

curlでRSSを取得し、XMLを解析して記事一覧を得ます。

```bash
curl -s "https://note.com/${NOTE_USERNAME}/rss"
```

取得できる情報:
- `<title>` — 記事タイトル
- `<link>` — 記事URL
- `<description>` — 記事の冒頭テキスト
- `<pubDate>` — 公開日時

### ステップ2: 投稿済みチェック

状態ファイル `memory/skills/note-to-x-state.md` を確認し、すでにXに投稿済みの記事URLをスキップします。

状態ファイルが存在しない場合は新規作成してください。

### ステップ3: ポスト文を生成

以下のルールに従い、noteの記事からX向けのポスト文を生成します。

**生成ルール:**
1. 280文字（日本語は140文字）以内に収める
2. 記事の核心を1〜2文で要約する
3. 読者の興味を引くフック（問いかけ、驚き、共感）を入れる
4. 記事URLを末尾に含める
5. 関連するハッシュタグを1〜3個付ける
6. 宣伝臭くならないよう自然な文体にする

**テンプレート例:**

```
{フック文}

{記事の要約1〜2文}

{ハッシュタグ}
{記事URL}
```

**良い例:**
```
「AIに仕事を奪われる」ではなく「AIと一緒に仕事を変える」という視点で書きました。

変化を恐れるより、変化の波に乗る方法を探した方がずっと楽しいという話。

#AI #キャリア #働き方
https://note.com/simimaro/n/xxxxx
```

### ステップ4: ユーザー確認

生成したポスト文をユーザーに提示し、承認を得てから投稿します。

```
📝 以下の内容でXに投稿します。よろしいですか？

---
[生成したポスト文]
---

→ このまま投稿 / 修正する / キャンセル
```

### ステップ5: Xに投稿

承認後、twclawコマンドでXに投稿します。

```bash
twclaw tweet "{生成したポスト文}"
```

### ステップ6: 状態を更新

投稿成功後、`memory/skills/note-to-x-state.md` に記録を追加します。

```markdown
## 投稿履歴

| 日時 | 記事タイトル | 記事URL | ポストURL |
|------|-------------|---------|----------|
| 2026-02-25 10:30 | 記事タイトル | https://note.com/... | https://x.com/... |
```

## 一括投稿モード

複数記事をまとめて投稿する場合:

1. 最新N件の未投稿記事を取得
2. 各記事のポスト文を一括生成
3. 一覧をユーザーに提示
4. 承認された記事のみ順次投稿
5. 連続投稿の間隔は最低5分空ける（スパム防止）

## マガジン指定

特定のマガジンの記事のみを対象にする場合:

```
https://note.com/{NOTE_USERNAME}/m/{MAGAZINE_ID}/rss
```

ユーザーがマガジンIDを指定した場合はこちらのURLを使用してください。

## エラーハンドリング

| エラー | 対処 |
|--------|------|
| RSS取得失敗 | ネットワーク確認を促す。3回リトライ後に停止 |
| 環境変数未設定 | セットアップ手順を表示して設定を案内 |
| twclaw未インストール | `clawhub install opentweet/x-poster` を案内 |
| X投稿失敗（レート制限） | 15分待機後にリトライ |
| X投稿失敗（認証エラー） | APIキーの確認を促す |

## セキュリティ注意事項

- APIキーは環境変数で管理し、SKILL.mdやコードに直書きしない
- 投稿前に必ずユーザー確認を取る（自動投稿の暴走防止）
- レート制限を尊重し、短時間の大量投稿を避ける

## 設定のカスタマイズ

ユーザーが以下を指定した場合は、それに従ってください:

- **投稿スタイル**: カジュアル / フォーマル / ユーモア
- **ハッシュタグ**: 固定タグの追加指定
- **投稿タイミング**: 即時 / スケジュール指定
- **対象記事**: 最新N件 / 特定マガジン / 日付範囲指定
