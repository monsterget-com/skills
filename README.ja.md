# 🛡️ MonsterGet Skills — AI のための BAN 対策 Web スクレイピング

> **ブロックされるのは、もう終わり。あなた自身のブラウザから TikTok、X/Twitter、LinkedIn、Upwork、App Store、Google Play を収集 —— すでにログイン済みのセッションをそのまま使います。AI が全自動、設定ゼロ、永久無料。**

[English](README.md) · [简体中文](README.zh-CN.md) · **日本語** · [Español](README.es.md) · [Português](README.pt.md)

[![永久無料](https://img.shields.io/badge/🆓-永久無料-22bb33?style=flat-square)](https://monsterget.com)
[![AI ネイティブ](https://img.shields.io/badge/🤖-AI%20%E3%83%8D%E3%82%A4%E3%83%86%E3%82%A3%E3%83%96-2196F3?style=flat-square)](https://monsterget.com)
[![1000万件](https://img.shields.io/badge/📦-%E7%99%BB%E9%8C%B2%E3%81%A71000%E4%B8%87%E4%BB%B6-FF9800?style=flat-square)](https://monsterget.com)
[![Install via npx skills](https://img.shields.io/badge/🧩-Install%20via%20skills.sh-000?style=flat-square)](https://skills.sh)
[![Install via Claude Code](https://img.shields.io/badge/⚡-Install%20via%20Claude%20Code-6B46C1?style=flat-square)](https://github.com/monsterget-com/skills)

---

## ✨ これは何？

**MonsterGet Skills** は、あらゆる AI アシスタントを TikTok、X/Twitter、LinkedIn、Upwork、アプリストアデータの powerhouse に変えます —— アカウントを BAN されずに。

Web スクレイピングには公然の秘密があります：**サーバーサイドのスクレイパーはブロックされます。** TikTok、Instagram、LinkedIn —— どれもヘッドレスブラウザ、データセンター IP、プロキシプールと戦っています。こちらが強化すれば、向こうはもっと強くブロックする。勝てない軍拡競争です。

MonsterGet はゲームを変えます：**収集はあなた自身のブラウザの中で動きます**、本物のログインセッションで。TikTok には本物のユーザーに見える。あなたはデータを手に入れる。

| 手法 | BAN 対策 | セットアップ | コスト |
|------|---------|-------------|--------|
| ❌ サーバーサイド収集 | ❌ ブロックされる | 数時間の設定 | プロキシ + インフラ |
| ❌ ヘッドレスブラウザ | ❌ すぐ検出される | Selenium/Playwright | サーバー代 |
| ✅ **MonsterGet（あなたのブラウザ）** | ✅ **見えない** | **2 分、一度だけ** | **🆓 無料枠：1000万件** |

## 🚀 何ができる？

| 用途 | 得られるデータ |
|------|---------------|
| 🔍 **インフルエンサー発掘** | キーワードでクリエイター検索 → プロフィール・フォロワー数・アイコン付き CSV |
| 🎬 **動画リサーチ** | キーワードで動画検索 → 再生・いいね・コメント・共有 URL 付き CSV |
| 🏷️ **ハッシュタグ分析** | ハッシュタグを入力 → そのタグの全動画 CSV |
| 👤 **アカウント監査** | 特定クリエイターの全投稿動画を取得 → 完全な分析データ |
| 📊 **プロフィール一括取得** | 50+ アカウントを一度に → 集計済み CSV 1 本 |
| 💼 **LinkedIn プロフィール** | プロフィールヘッダー + About → 1 プロフィール 1 行 |
| 🧑‍💼 **LinkedIn 類似ユーザー** | 「おすすめユーザー」→ 名前、見出し、つながり |
| 🔎 **LinkedIn 求人** | 検索 URL から求人を収集、25 件/ページ、複数ページ / 自動全件 |
| 👥 **LinkedIn ユーザー検索** | キーワード・地域・業界で検索 → 名前、見出し、プロフィール URL |
| 🍎 **App Store レビュー** | App + 国ごとに iOS レビュー → 評価、タイトル、本文、開発者返信 |
| 🤖 **Google Play レビュー** | App + 言語ごとに Android レビュー → 評価、本文、バージョン、いいね数 |

結果はすべてクリーンな CSV ファイル —— Excel で開き、分析ツールに取り込み、AI に戻して食わせることもできます。

## 🤖 AI ネイティブ設計

主要な AI コーディングツール**すべて**に対応：

`Claude Code` · `Codex CLI` · `Cursor` · `Windsurf` · `Cline` · `Roo Code` · `Kilo Code` · `Copilot` · `Gemini CLI` · `Zed` · `Aider` · `Continue` · `Junie` · `Warp` · `Devin`

このスキルは**エージェント非依存**です。シェル操作はすべて JSON を出力するプロトコル化された独立スクリプトに委譲されるため、Claude Code でも他のツールでも同じように動作します。

オーケストレーションは AI が担当します：

```
🧠 AI：「市場調査のために TikTok データが必要です」
   ↓
🔗 あなたのブラウザで URL を開く
   ↓
🌐 本物の TikTok セッション + MonsterGet 拡張機能がデータを収集
   ↓
📥 AI が CSV をダウンロードして渡す
```

**Python、Selenium、プロキシ、CAPTCHA には一切触れません。** AI が段取りし、あなたのブラウザが収集する。

## 🎁 まともな料金体系

| プラン | クレジット | 同時実行 | 料金 |
|--------|-----------|---------|------|
| 無料 | **1000万件** | 1 | **🆓 $0 —— 永久** |
| メンバー | さらに多く | 並列数アップ | 良心的 |

裏はありません。「14 日で期限切れ」の偽無料枠もありません。1000 万件は本物です。

## 💬 ユーザーの声

> *「プロキシを 50 本ローテーションしても TikTok にブロックされ続けていました。MonsterGet はそのまま動く —— 毎回、初回で。」*
> —— **EC データアナリスト**

> *「Claude に『美容領域の TikTok クリエイターを 200 人探して』と頼みました。3 分後に CSV が返ってきました。コードは一行も書いていません。」*
> —— **マーケティング代理店オーナー**

> *「セットアップは 2 分。すでに 200 万件収集しました。まだ無料枠のままです。違法な気がしますが、どうやら大丈夫らしい。」*
> —— **グロースハッカー**

## ⏱️ 初回セットアップ —— 2 分、一度だけ

| ステップ | やること |
|---------|---------|
| 1 | [無料アカウント登録](https://monsterget.com) —— メール + パスワード、以上 |
| 2 | [ブラウザ拡張をインストール](https://monsterget.com/install) —— Chrome/Edge、ワンクリック |
| 3 | skill フォルダを AI クライアントにコピー → 完了 |

以降、**毎回の収集は一瞬です。** 設定は二度と不要。

## 📦 利用可能な Skill

| Skill | 機能 | タイプ数 |
|-------|------|----------|
| [🎵 tiktok-collector](skills/tiktok-collector/SKILL.md) | 動画検索、クリエイター発掘、ハッシュタグ、ユーザー動画/プロフィール、動画コメント・詳細、TikTok Shop 商品一覧/商品詳細/店舗詳細/店舗商品一覧 | 11 |
| [🐦 x-collector](skills/x-collector/SKILL.md) | 検索フィード、ユーザー検索、プロフィール、ユーザー投稿、投稿詳細/コメント、ホームフィード | 7 |
| [💼 linkedin-collector](skills/linkedin-collector/SKILL.md) | LinkedIn プロフィール + About、類似ユーザー、一括取得、求人検索、ユーザー検索、求人詳細 | 5 |
| [💼 upwork-collector](skills/upwork-collector/SKILL.md) | Upwork 求人検索（URL / ページ数 / autoAll） | 1 |
| [⭐ app-reviews-collector](skills/app-reviews-collector/SKILL.md) | iOS App Store + Android Google Play レビュー、多国・多言語 | 2 |
| [📊 app-reviews-analyst](skills/app-reviews-analyst/SKILL.md) | レビューCSV → 指標 + 単一HTMLレポート（Python 3.10+） | CSV → レポート |

**合計 26 タイプ**、すべて Agent API（`scrapers_api` v4、カタログ版は内容フィンガープリントで自動更新・現在 `45737`、拡張 **1.8.0+**、App Store / Google Play レビューは **1.12.0+**、TikTok Shop は最新拡張を推奨）経由。

## 🔧 インストール方法

**コマンドを覚える必要はありません。** AI アシスタント（Claude Code / Codex / Cline など）を開いて、チャットでこう送るだけ：

> 💬 tiktok-collector スキルをインストールして。https://github.com/monsterget-com/skills

> 💬 x-collector スキルをインストールして。https://github.com/monsterget-com/skills

> 💬 linkedin-collector スキルをインストールして。https://github.com/monsterget-com/skills

> 💬 upwork-collector スキルをインストールして。https://github.com/monsterget-com/skills

> 💬 app-reviews-collector スキルをインストールして。https://github.com/monsterget-com/skills

> 💬 app-reviews-analyst スキルをインストールして。https://github.com/monsterget-com/skills

AI が自動でリポジトリをクローンし、ランタイムをインストールして、自身を設定します。

### AI が行うこと

1. リポジトリをクローン
2. `skills/<skill>/` を `~/.monsterget/skills/<skill>/` にコピー（**共有ランタイムディレクトリ** — スキルごとに並べて配置）
3. 自分のカスタム指示 / rules ファイルに一行ポインタを追加

ランタイムが一箇所（`~/.monsterget/skills/`）に置かれるため、**あなたのすべての AI クライアントがそれを共有します**。一度インストールすれば、Claude Code / Codex / Cursor / Cline のどれからでも使えます。

**手動でインストールしたい？** 各 skill フォルダの `INSTALL.md` を参照してください（手動手順とクライアント別のポインタ位置）。

**シェルを使えない環境**（ブラウザ版 ChatGPT など）？ 選んだ `skills/<skill>/SKILL.md` の内容をカスタム指示に貼り付け、AI の案内に従ってください。

## 🧠 アーキテクチャ（実際に起きていること）

```
AI ──▶ taskId を生成 + ブラウザ URL を開く
         │
あなたのブラウザ ──▶ MonsterGet 拡張が TikTok / X / LinkedIn / Upwork / アプリストアのタブで収集を実行
                   │
                行がサーバーバッファへ ──▶ AI がポーリングして CSV をダウンロード
```

**配信後、サーバーにデータは残りません。** プライバシー最優先の設計。

## 📄 ライセンス

MIT —— [LICENSE](LICENSE) を参照。

---

> **反ボットシステムと戦うのはもうやめませんか？** [無料登録 →](https://monsterget.com)
>
> *1000 万件。1 つのブラウザセッション。BAN されたアカウントはゼロ。*
