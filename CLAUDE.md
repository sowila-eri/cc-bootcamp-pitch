# cc-bootcamp-pitch — 画像版 販売スライド自動生成

商品情報（YAML）から、cc-slides エンジンを使って **PNG画像のセールススライド**を自動生成する。

このプロジェクトは **`../cc-slides/` の薄い変換層** として動く。cc-slides 本体は変更しない。

## 設計原則（最重要）

**「売れる構造を再現可能に生成する」ことが主目的。**

### 価値判断

- デザイン < 構造
- 装飾 < 再現性
- 個別調整 < 標準化
- 「説明」より「理解」

### 行動原則

- 最初は最小構成
- 余計な機能は追加しない
- 1スライド1メッセージ
- 抽象禁止（必ず具体）
- 迷ったら「やらない」を優先

## 仕様の正本（7層の契約）

| 領域 | 正本 |
|------|------|
| プロジェクト境界（何を作り何を作らないか） | `docs/SCOPE-SPEC.md` |
| 入力YAMLの仕様（何を受け取るか） | `docs/INPUT-SPEC.md` |
| 出力（中間JSON / PNG）の仕様（何を返すか） | `docs/OUTPUT-SPEC.md` |
| ヒアリング工程（どう聞くか） | `docs/HEARING-SPEC.md` |
| **訴求軸の定義辞書（どんな角度で売るか）** | `docs/POSITIONING-SPEC.md` |
| ストーリー設計（どんな心理導線で売るか） | `docs/STORY-SPEC.md` |
| デザイン設計（どんな視覚で見せるか） | `docs/DESIGN-SPEC.md` |
| 訴求検出プロンプト | `prompts/detect_positioning.prompt.md` |
| スライド生成プロンプト（文体・トーン） | `prompts/slides.prompt.md`（standard）/ `prompts/slides.attack.prompt.md`（attack） |
| 実行手順 | `.cursor/skills/generate-pitch/SKILL.md` |

機能追加・変更の提案を受けたら、まず `SCOPE-SPEC.md` を確認する。
仕様変更は必ず正本を先に更新し、参照側を追従させる。

**デスクトップ版 Claude Code への引き継ぎ**（現状・再開コマンド）: `docs/DESKTOP-HANDOFF.md`

## コマンド

```bash
pip install -r requirements.txt        # 初回のみ
cp product.example.yaml product.yaml   # 入力テンプレを複製
# product.yaml を編集
python3 generate.py                     # 生成（output/ にPNG出力）
python3 generate.py --dry-run           # 中間JSONまでで停止（cc-slides呼ばない）
python3 generate.py --input other.yaml  # 入力ファイル指定
python3 generate.py --engine manual     # AI Studio用日本語手順書を出力（API不通時）
python3 regenerate_slide.py --design output/.../image-design.json --slide N --slides-dir output/.../slides
```

**⚠️ 生成が失敗したときの対処フロー → `docs/OPERATION-GUIDE.md` を参照**

## プロジェクト構成

```
cc-bootcamp-pitch/
├── CLAUDE.md                # このファイル
├── README.md
├── .env                     # ANTHROPIC_API_KEY（gitignore）
├── .env.example
├── requirements.txt
├── product.yaml             # 入力（ユーザーが編集）
├── product.example.yaml
├── generate.py              # メイン処理（薄い変換層）
├── docs/
│   ├── SCOPE-SPEC.md
│   ├── INPUT-SPEC.md
│   ├── OUTPUT-SPEC.md
│   ├── HEARING-SPEC.md
│   ├── POSITIONING-SPEC.md      # 訴求軸の定義辞書
│   ├── STORY-SPEC.md
│   ├── DESKTOP-HANDOFF.md   # デスクトップ版 Claude Code 引き継ぎ（現状・再開手順）
│   └── DESIGN-SPEC.md
├── prompts/
│   ├── detect_positioning.prompt.md  # 訴求検出プロンプト（Step 1）
│   ├── slides.prompt.md              # Step 2（standard）
│   └── slides.attack.prompt.md       # Step 2（attack・15枚固定）
├── output/                  # 生成物（gitignore）
│   └── {商品名}_{YYYYMMDD}_{HHMMSS}/
│       ├── image-design.json   # cc-slidesへの入力
│       └── slides/
│           ├── slide-1.png
│           ├── slide-2.png
│           └── ...
└── .cursor/skills/generate-pitch/SKILL.md
```

## 処理フロー

```
product.yaml 読込
  ↓
[Step 1] Claude API で訴求軸を検出
  ↓ {primary_angle, secondary_angle, reasoning}
detected_positioning.json 書き出し
  ↓
[Step 2] Claude API で訴求軸に従ったセクション原稿 + purpose 生成
  ↓ image-design.json 形式
output/{商品名}_{YYYYMMDD}_{HHMMSS}/image-design.json 書き出し（実行ごとに新規フォルダ）
  ↓
node ../cc-slides/slides/engine/generate.js を subprocess で呼ぶ
  ↓ Gemini API で画像生成
output/{商品名}_{YYYYMMDD}_{HHMMSS}/slides/slide-N.png
```

`meta.positioning.primary_angle` を YAML で指定すれば Step 1 はスキップ（手動オーバーライド）。
`meta.sales_mode: attack` で Step 2 は **15枚固定**のプロンプト（`slides.attack.prompt.md`）を使用。

## スライド構成

- **standard（既定）**: 10セクション + `extra_sections` 最大5（計10〜15枚）。順序は `docs/STORY-SPEC.md` §2。
- **attack**: 15枚固定。`docs/STORY-SPEC.md` §5。`extra_sections` は生成に使わない。

従来の一行フロー（standard）:

```
problem → empathy → risk → market → solution → differentiator → trust → offer → price → cta
```

## スタイルプリセット

`product.yaml` の `meta.style` で指定。詳細は `docs/DESIGN-SPEC.md`:

- `stripe`（推奨デフォルト）/ `apple` / `google` / `mckinsey` / `notion` / `figma` / `canva` / `netflix` / `nike` / `muji`

## cc-slides との関係

- 解決順序: **`../cc-slides/` を優先**（従来どおり）。無い場合のみ `vendor/cc-slides/`（任意の同梱用）
- 本プロジェクトは上記を**呼び出す側**
- cc-slides 本体（`generate.js` / STYLES 定義）は**変更しない**
- cc-slides の `.env`（GOOGLE_AI_API_KEY）が設定済みであることが前提

## ヒアリングフロー（Cursor での標準操作）

ユーザーが新しい商品でスライドを作る場合:

1. 「**販売スライド作って**」と言う → SKILL.md が起動
2. AI が「商品情報をできるだけ細かく共有してください」と聞く（Q0）
3. ユーザーが LP・メモ・資料をそのまま貼る
4. AI が整理して不足だけ聞く（Q-Δ）
5. AI が **standard / attack（15枚）** を平易な二択で確認（Q6.5）
6. AI がデザインスタイルを提示して選んでもらう（Q7）
7. AI が訴求軸の推奨 + 8選択肢を提示して選んでもらう（Q8）
8. `product.yaml`（`meta.sales_mode`・`meta.positioning` 等）が確定 → 生成実行

## トリガー

| ユーザーの発話 | 動作 |
|--------------|------|
| 「販売スライド作って」「ヒアリングしてください」 | SKILL.md 起動 → Q0 から開始 |
| 「この情報でスライド作って」（情報を貼る） | Q0 として受け取り → AI整理 → Q-Δ → Q6.5 → Q7 → Q8 |
| 「15枚・ライブ直後向け」 | `meta.sales_mode: attack` を `product.yaml` に追記 → 再生成 |
| 「いつもの構成に戻す」 | `meta.sales_mode` を削除または `standard` → 再生成 |
| 「スタイル変えたい」 | `product.yaml` の `meta.style` を変更 → 再生成 |
| 「訴求を変えたい」 | `product.yaml` の `meta.positioning.primary_angle` を変更 → 再生成 |
| 「文体変えたい」 | `prompts/slides.prompt.md` を編集 → 再生成 |
| 「構成変えたい」 | `docs/STORY-SPEC.md` を更新 → 関連ファイル追従 |

## エラー発生時の振る舞い

生成中にエラーが発生したとき、**自動で判断して次のフローを提示する**。詳細手順は `docs/OPERATION-GUIDE.md` を参照。

**API自動生成（`python3 generate.py`）のエラー：**

| エラー・状況 | 提示するフロー |
|---|---|
| 503 / タイムアウトが数枚出た | Step② 個別再生成（`regenerate_slide.py`）を案内 |
| 503 / タイムアウトが大半（5枚以上） | Step③ AI Studio 手動生成を案内。Gemini 混雑時は ChatGPT も選択肢として提示 |
| API が完全に応答しない | `python3 generate.py --engine manual` で手順書を出力し、AI Studio / ChatGPT の手順を案内 |
| 429 Rate Limit | 少し待って再実行を案内。並列数を下げる提案（`CONCURRENCY=1`）も添える |

**AI Studio / ChatGPT 手動生成時のエラー：**

| エラー・状況 | 提示するフロー |
|---|---|
| 指定と違う文言・画像が出た（ハルシネーション） | 同じプロンプトをそのまま再実行を促す。新しいチャットを開くことも提案。それでも続く場合はプロンプト末尾に「日本語テキストを一字一句正確に描画してください」を追記する手順を案内 |

---

## セッション引き継ぎ（2026-05-15 未明）

### 現在の作業状態

**作業モード：AI Studio 手動生成中**（API 503 多発のため）

| 項目 | 内容 |
|---|---|
| 使用モデル | `gemini-3.1-flash-image-preview`（AI Studio） |
| 出力フォルダ | `output/claude_code_7day_bootcamp_20260514_215652/` |
| image-design.json | 生成済み（15枚分） |
| 手順書 | `output/claude_code_7day_bootcamp_20260514_215652/manual_procedure.md` |

### スライド生成状況

| スライド | 状態 | 備考 |
|---|---|---|
| slide-1〜3 | ✅ 完了 | 旧プロンプト形式（前の会話リセット文なし） |
| slide-4〜13 | ✅ 完了 | 修正版プロンプト適用済み |
| **slide-14** | ⚠️ **保留** | `cta.deadline` の文言が誤り → 要確認・修正後に再生成 |
| slide-15 | ❌ 未生成 | slide-14 完了後に実施 |

### slide-14 の課題（最優先で対応）

`product.yaml` の `cta.deadline: "説明会終了後のみお申し込みいただけます"` という文言が、元の商品情報にはなかった可能性がある。ユーザーに正しい締め切り・申込タイミングを確認してから `product.yaml` を修正し、slide-14 を再生成すること。

確認項目：
- `cta.deadline`：正しい締め切り文言は何か？
- `cta.method`：申込方法は合っているか？
- `cta.url`：正しいURLか？

### 今セッションで行った主な変更

**`product.yaml`**
- `target.desired_outcome`：「自分の用事」→「自分のシステム」に修正
- `instructor.achievements`：佐藤将司本人の実績のみに絞る（2項目）
- `instructor.provider`：みかみ（アドネス社）の情報を新フィールドに分離

**`prompts/slides.attack.prompt.md`**
- 絶対条件に文字数制限（main 20字・sub 30字・other 15字）を追加
- タイポグラフィポスター契約（attack_hook/speed/future/decision に適用）
- attack_compare 2ゾーン比較契約を追加
- attack_proof で佐藤将司とみかみの混在禁止を明示
- 語彙ルール（「用事」「もの」等の曖昧語禁止）を追加

**`cc-slides/slides/engine/` に追加した新エンジンファイル（cc-slides 本体は無傷）**
- `generate.gemini31.js`：gemini-3.1-flash-image-preview（並列・タイムアウト・リトライ付き）
- `generate.gemini25.js`：gemini-2.5-flash-image（安定版・正方形）
- `generate.imagen4.js`：imagen-4.0-fast-generate-001（REST API・AbortSignal）
- `generate.manual.js`：AI Studio 用日本語手順書エクスポート

**`generate.py`**
- `--engine` フラグ追加（gemini31 が既定）
- `load_dotenv(..., override=True)` に修正（環境変数の空値上書き対策）
- `--engine manual` 時は PNG 検証をスキップ

**`docs/INPUT-SPEC.md` / `product.example.yaml`**
- `desired_outcome` の曖昧語禁止を明記
- `instructor.provider` フィールドを追加・混在禁止ルールを追記

### Git チェックポイント

| タグ | 状態 |
|---|---|
| `checkpoint/11-slides-before-15` | 11枚構成 |
| `checkpoint/15-slides-attack` | 15枚Attack構成 |
| `checkpoint/gemini25-migration` | gemini25 移行 |
| **次にやること** | slide-14 修正→15 完了後に `checkpoint/manual-session-complete` タグを打つ |

### 次セッションでやること

1. ユーザーに `cta.deadline` / `cta.method` / `cta.url` の正しい内容を確認
2. `product.yaml` の cta セクションを修正
3. slide-14 を再生成（手順書から）
4. slide-15 を生成
5. 全15枚を確認・必要なら差し替え
6. コミット＆タグ（`checkpoint/manual-session-complete`）
7. DESKTOP-HANDOFF.md を更新
