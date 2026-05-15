# 運用ガイド — スライド生成の標準フロー

このファイルはスライド生成を実際に行う際の**標準的な手順と判断基準**をまとめたものです。

---

## 基本方針

```
① 自動生成（gemini31）を試みる
    ↓ 失敗スライドが出たら
② 個別に再生成（regenerate_slide.py）
    ↓ それでも通らなかったら

  【急がない場合】
  時間を置いて①から再試行（深夜〜早朝が安定しやすい）

  【急ぐ場合】
③ AI Studio / ChatGPT 手動生成に即切り替え
```

---

## Step ① 自動生成（通常はこれだけ）

```bash
cd /path/to/cc-bootcamp-pitch
python3 generate.py
```

- エンジン：`gemini-3.1-flash-image-preview`（DEFAULT）
- 並列数：2 / タイムアウト：90秒 / リトライ：最大3回
- 出力先：`output/{商品名}_{日時}/slides/slide-1.png` 〜

**503 / タイムアウトが出た場合：**
- **急がない場合** → 時間帯を変えて再実行（16:00〜24:00 は特に混雑しやすい。深夜〜早朝が安定）
- **急ぐ場合** → Step③ の手動生成に即切り替え

---

## Step ② 失敗した枚だけ再生成

自動生成で一部だけ失敗した場合、Claude の API 課金なしで画像だけ再生成できます。

```bash
python3 regenerate_slide.py \
  --design output/{フォルダ名}/image-design.json \
  --slide 6 \
  --slides-dir output/{フォルダ名}/slides

# 複数枚まとめて（例：6, 8, 11番）
for i in 6 8 11; do
  python3 regenerate_slide.py \
    --design output/{フォルダ名}/image-design.json \
    --slide $i \
    --slides-dir output/{フォルダ名}/slides
  sleep 15
done
```

---

## Step ③ AI Studio 手動生成（急ぎ・API完全不通時）

### 手順書の出力

```bash
python3 generate.py --engine manual
```

または既存の `image-design.json` から：

```bash
cd /path/to/cc-slides
node slides/engine/generate.manual.js \
  --design /path/to/output/{フォルダ名}/image-design.json \
  --out /path/to/output/{フォルダ名}
```

→ `output/{フォルダ名}/manual_procedure.md` が生成される

### 使えるツールと選び方

| ツール | モデル | 品質 | 備考 |
|---|---|---|---|
| **AI Studio**（推奨） | `gemini-3.1-flash-image-preview` | ◎ | 無料枠あり。混雑時に制限がかかることがある |
| **ChatGPT**（代替） | GPT-4o（DALL-E）| ◎ | Geminiが制限・混雑時の代替として有効。ブレが少なく品質高め |

### AI Studio での手順

1. [AI Studio を開く](https://aistudio.google.com/prompts/new_chat)
2. モデルを **`gemini-3.1-flash-image-preview`** に選択
3. `manual_procedure.md` を開き、各スライドのプロンプトブロックを**1枚ずつコピー**して実行
4. 生成された画像をダウンロード → `slides/slide-N.png` として保存

### ChatGPT での手順（Gemini が制限・混雑のとき）

1. [ChatGPT を開く](https://chatgpt.com) （GPT-4o を使用）
2. `manual_procedure.md` の各スライドのプロンプトブロックをコピー
3. プロンプトの**冒頭に以下を追加**してから貼り付け：
   ```
   以下の指示に従って、16:9（横長）のスライド画像を1枚生成してください。
   ```
4. 生成された画像をダウンロード → `slides/slide-N.png` として保存

> **ChatGPT のポイント**
> - 画像のアスペクト比は「横長（16:9）」を明示すると良い
> - 日本語テキストの精度が高く、ブレが少ない傾向がある
> - 1チャットで複数枚続けて生成すると前の文脈を引きずることがある → **1枚ごとに新しいチャットを開く**のが安全

### どちらでもハルシネーション（違う文言が出た）が起きたら

- 同じプロンプトをそのまま再実行（確率的なので再試行で解決することが多い）
- 新しいチャットを開いて再実行する
- それでも続く場合はプロンプト末尾に「日本語テキストを一字一句正確に描画してください」を追記

---

## エンジン選択の判断基準

| 状況 | 使うコマンド |
|---|---|
| 通常の生成 | `python3 generate.py`（gemini31がデフォルト） |
| 一部だけ失敗した | `python3 regenerate_slide.py --slide N` |
| API が全滅している | `python3 generate.py --engine manual` |
| 緊急で全枚今すぐ欲しい | `python3 generate.py --engine manual` → AI Studio |

## 時間に余裕があるときの最高品質フロー

standard（10枚）と attack（15枚）を**両方生成してスライドを選び組み合わせる**のが、最も売れるスライドになる。

```bash
# 1. standard で生成
python3 generate.py --input product.yaml  # meta.sales_mode: standard に変更しておく

# 2. attack で生成
python3 generate.py --input product.yaml  # meta.sales_mode: attack に変更しておく

# 3. 両方の output を見比べて、良い枚を選んで組み合わせる
```

**なぜ組み合わせが最強か：** standard は「納得・信頼」重視の構成、attack は「感情・スピード」重視の構成。それぞれ強いスライドが異なる枚に出るため、人間の目で選んで組み合わせると両方の強みが活きる。

---

### ⚠️ 使ってはいけないエンジン

| エンジン | 理由 |
|---|---|
| `--engine imagen4` | プロンプト内の指示文が全部テキストとして描画される。日本語も全滅。このプロジェクトには完全に不向き |
| `--engine gemini3` | 旧プレビュー。503が頻発。gemini31が使えない状況でも基本使わない |

---

## よくあるエラーと対処

| エラー | 原因 | 対処 |
|---|---|---|
| `503 Service Unavailable` | Google API の混雑 | 時間を置いて再実行（深夜〜早朝が安定） |
| `timeout after 90000ms` | API が応答しない | 同上。並列数が多い場合は `CONCURRENCY=1` に下げる |
| `429 Too Many Requests` | 短時間に送りすぎ | `CONCURRENCY` を下げる / 間隔を空ける |
| `ANTHROPIC_API_KEY が設定されていません` | `.env` の上書きが効いていない | `.env` に `ANTHROPIC_API_KEY=sk-ant-...` が正しく書かれているか確認 |
| AI Studioでハルシネーション | モデルが前の会話を引きずっている | 新しいチャットを開いて再実行 |

---

## 各エンジンファイルの場所

```
cc-slides/slides/engine/
├── generate.js            # 旧デフォルト（gemini-3-pro-image-preview）
├── generate.gemini31.js   # 推奨（gemini-3.1-flash-image-preview・並列・リトライ付き）
├── generate.gemini25.js   # 緊急用（gemini-2.5-flash-image・安定だが正方形）
├── generate.manual.js     # 手順書出力（日本語・AI Studio用）
└── generate.imagen4.js    # ⚠️ 非推奨（日本語テキスト全滅）
```
