# 販売スライド画像生成スキル

ユーザーが「販売スライド作って」「画像で生成して」と言ったら、このスキルで `output/` に PNG を生成する。

## 設計原則

「**売れる構造を再現可能に生成する**」
- デザイン < 構造 / 装飾 < 再現性 / 個別調整 < 標準化
- 「説明」より「理解」

## 実行フロー

### 1. 事前確認

- [ ] `.env` に `ANTHROPIC_API_KEY` があるか
- [ ] `../cc-slides/` が存在し、`.env` に `GOOGLE_AI_API_KEY` があるか
- [ ] `../cc-slides/slides/engine/` で `npm install` 済みか
- [ ] `product.yaml` が存在するか
- [ ] 依存（`pip install -r requirements.txt`）が済んでいるか

### 2. 入力の確認 / ヒアリング

仕様の正本:
- **何を聞くか・何が必要か** → `docs/INPUT-SPEC.md`
- **どう聞くか** → `docs/HEARING-SPEC.md`
- **訴求軸の定義** → `docs/POSITIONING-SPEC.md`

#### 進行ルール（HEARING-SPEC § 3 準拠）

**Q0 — 自由記述フェーズ**:
- 最初の1問のみ: 「商品情報をできるだけ細かく共有してください」
- LP・営業資料・メモの貼り付けもOKと伝える
- 1問ずつ聞かない（HEARING-SPEC § 3.6「Q0 で全部出してもらうのが基本」）

**AI整理フェーズ**:
- INPUT-SPEC.md のフィールド構造に従って自動分類
- 整理結果を「こう理解しました」形式で提示（HEARING-SPEC § 3.2 のテンプレ）
- 不足項目・AI推測項目を明示する

**Q-Δ — 不足補完フェーズ**:
- 不足している必須項目だけをピンポイントで質問（最大3問/メッセージ）
- 全必須項目が揃うまで繰り返す
- **講座・ブートキャンプ・デジタルコンテンツ（情報プロダクト型）**のときは、`docs/HEARING-SPEC.md` §4 の **「情報・教育プロダクト」** に従い、**伴走する人 vs 主催・代表**を切り分けて `product.yaml` に反映（`meta.product_kind: info_education` / `instructor.organization_credibility`）

**Q6.5 — スライドの「立ち方」（`meta.sales_mode`）**:
- HEARING-SPEC.md § 3.4 に従い、**standard（10+任意追加）** と **attack（15枚固定）** を平易な二択で確認
- 確定後、`attack` なら `meta.sales_mode: attack` を `product.yaml` に書く

**Q7 — スタイル選択**:
- DESIGN-SPEC.md § 3 の表を提示
- Q0 で既に言及があれば省略可

**Q8 — 訴求確定（必須・絶対スキップしない）**:
- 全情報が揃ったら、AI が内部で訴求検出を実行
- 推奨 + 全8選択肢を提示（HEARING-SPEC § 3.5 のテンプレに従う）
- ユーザーが選択（番号・名前・「OK」）
- **選ばれた訴求を `meta.positioning.primary_angle` に書き込む**（再現性のため必須）
- Q8 を経ずに生成しない

### 3. 生成

```bash
python3 generate.py
```

別の入力なら `--input filename.yaml`、確認だけなら `--dry-run`。

### 4. 結果の報告

- 出力ディレクトリパスを伝える
- スライド枚数を伝える
- `open output/{商品名}_{YYYYMMDD}_{HHMMSS}/slides/` で確認するよう促す（実行ごとに別フォルダ）

## エラー時の対応

| エラー | 原因 | 対応 |
|--------|------|------|
| `ANTHROPIC_API_KEY が設定されていません` | .env未作成 or キー未記入 | `.env.example` をコピーしてキーを記入 |
| `cc-slides エンジンが見つかりません` | ../cc-slides/ がない | cc-slides を別途配置するよう案内 |
| `Claudeの応答がJSONとして解釈できませんでした（positioning detection）` | 検出応答破綻 | 再実行を促す。3回失敗したら detect_positioning.prompt.md を確認 |
| `Claudeの応答がJSONとして解釈できませんでした（slides generation）` | スライド応答破綻 | 再実行を促す。3回失敗したら該当モードのプロンプトを確認（`attack` なら `slides.attack.prompt.md`） |
| `attack モードでは images は 15 要素必須` | Claude が15枚以外を返した | 再実行。改善するなら `prompts/slides.attack.prompt.md` の「絶対条件」を強調 |
| `primary_angle=... が許可値外` | 検出が変な値を返した | 自動的に default（efficiency）にフォールバック。続行可 |
| `meta.positioning.primary_angle=... は許可値外` | 手動指定ミス | POSITIONING-SPEC.md § 3 の key 一覧を提示 |
| `不正な style` | meta.style の指定ミス | DESIGN-SPEC.md § 3 の許可値を提示 |
| `cc-slides の実行に失敗` | Gemini API キー or レート制限 | cc-slides の .env を確認、時間を空けて再試行 |

## 調整対応

| 要望 | 対応箇所 |
|------|----------|
| 文体・トーン変更 | `prompts/slides.prompt.md` |
| スライド枚数・構成 | `meta.sales_mode`（`standard` / `attack`）と `docs/STORY-SPEC.md` |
| Standard のみ追加枚 | `product.yaml` の `extra_sections` |
| デザインスタイル変更 | `product.yaml` の `meta.style` |
| 構成順を変更 | `docs/STORY-SPEC.md` を起点に他正本へ伝搬 |
| サイズ・形式変更 | `product.yaml` の `meta.preset` |
| 訴求軸を変える（自動検出を上書き） | `product.yaml` の `meta.positioning.primary_angle` |
| 訴求軸の定義を変える | `docs/POSITIONING-SPEC.md` を起点 |
| 訴求検出ロジックを変える | `prompts/detect_positioning.prompt.md` |

**生成ロジック（generate.py）はできるだけ触らない。** 構造変更が必要な場合のみ。

## スコープ

プロジェクト境界の正本は `docs/SCOPE-SPEC.md`。

機能追加・変更の提案を受けたら:
1. SCOPE-SPEC を確認
2. 記載がなければ設計原則で判定
3. それでも曖昧ならユーザー確認
