# cc-bootcamp-pitch

Claude Code ブートキャンプの販売スライドを **画像（PNG）** として自動生成するツール。

cc-slides エンジンの薄い変換層として動く。

## 前提

- **`../cc-slides/`** が存在し初回セットアップ済み（**こちらを優先**）。無い場合のみ **`vendor/cc-slides/`** に同じ構成をコピー可（詳細は `vendor/README.md`）
- cc-slides の `.env` に `GOOGLE_AI_API_KEY` 設定済み
- Python 3 + Node.js が使える環境

## 初回セットアップ

### 1. 依存をインストール

```bash
pip install -r requirements.txt
```

### 2. APIキーを設定

```bash
cp .env.example .env
```

`.env` を開き、`ANTHROPIC_API_KEY` に Anthropic Console で取得したキーを記入。

### 3. 入力ファイルを準備

```bash
cp product.example.yaml product.yaml
```

`product.yaml` を編集して、自分の商品情報を記入する。

## 使い方

```bash
python3 generate.py
```

`output/{商品名}_{YYYYMMDD}_{HHMMSS}/slides/` に PNG が出力される（実行のたびに新しいフォルダ）。

### 中間JSONだけ確認したい

```bash
python3 generate.py --dry-run
```

`image-design.json` だけ生成し、cc-slides は呼ばない。

### 別の入力ファイルを使う

```bash
python3 generate.py --input another.yaml
```

### 1枚だけ画像を差し替えたい（JSONはそのまま）

```bash
python3 regenerate_slide.py \
  --design output/（日付フォルダ）/image-design.json \
  --slide 9 \
  --slides-dir output/（同じフォルダ）/slides
```

`--slide` は **1始まり**。Claude は呼ばず、その JSON の該当枚だけ cc-slides で描き直します。

## スタイル変更

`product.yaml` の `meta.style` を書き換えるだけ:

```yaml
meta:
  style: mckinsey   # stripe / apple / google / mckinsey / notion / figma / canva / netflix / nike / muji
```

## エラーが出たとき・手動生成したいとき

**→ まず [`docs/OPERATION-GUIDE.md`](docs/OPERATION-GUIDE.md) を確認してください。**

よくある状況と対処：

| 状況 | 対処 |
|---|---|
| 503 / タイムアウトで一部失敗 | `python3 regenerate_slide.py --slide N` で個別再生成 |
| API が全滅・急ぎで欲しい | `python3 generate.py --engine manual` → AI Studio / ChatGPT で手動生成 |
| AI Studio / ChatGPT でハルシネーション | 同じプロンプトで再実行・新しいチャットを開く（確率的に解消）|

詳細な手順・判断フロー・ツール別の使い方は `docs/OPERATION-GUIDE.md` にまとめてあります。
