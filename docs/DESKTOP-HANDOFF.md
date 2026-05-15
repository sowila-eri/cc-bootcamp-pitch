# デスクトップ版 Claude Code 引き継ぎメモ

このファイルは **同じリポジトリを別セッションで開き直すとき** の現状まとめです。ここを読めば前チャットの文脈なしで再開できます。

---

## 1. リポジトリの役割

| 項目 | 内容 |
|------|------|
| 場所 | `cc-bootcamp-pitch`（cc-slides の **薄い変換層**。cc-slides 本体は変更しない） |
| 入力 | `product.yaml` |
| 処理 | Claude（訴求検出 → スライド原稿 `image-design.json`）→ **cc-slides**（Gemini で PNG） |
| 出力 | `output/{output_name}_{日時}/` に `image-design.json`・`slides/slide-*.png` |

詳細の正本一覧は **`CLAUDE.md`** の表を参照。

---

## 2. いまの `product.yaml` の要点

- **`meta.sales_mode: attack`** … **15枚固定**の高テンポ構成（`prompts/slides.attack.attack.prompt.md` を使用）
- **`meta.style: stripe`** … 純白＋ネイビー＋紫
- **`meta.positioning.primary_angle: beginner_safe`** … 手動指定（訴求検出 Step 1 はスキップ）
- **`meta.product_kind: info_education`**
- **講師**：佐藤将司（ブートキャンプ専任）。みかみは `instructor.provider` として分離済み

---

## 3. 現在の完成状態（2026-05-15時点）

**15枚全スライド完成済み。**

| フォルダ | 内容 | 品質 |
|---|---|---|
| `output/claude_code_7day_bootcamp_20260514_215652/slides/` | AI Studio（gemini-3.1）手動生成 | ◎ 最高品質 |
| `output/claude_code_7day_bootcamp_20260514_215652_gemini31_retry/slides/` | gemini31 API自動（5/15成功） | ○ 参考用 |
| `output/claude_code_7day_bootcamp_20260514_155423_imagen4/slides/` | imagen4 自動（15/15成功だが品質✕） | ✕ 使用不可 |

---

## 4. 画像生成の運用フロー

**→ `docs/OPERATION-GUIDE.md` を参照**

要点だけ抜粋：

```bash
# 通常の自動生成（gemini31がデフォルト）
python3 generate.py

# 失敗した枚だけ再生成
python3 regenerate_slide.py --design output/.../image-design.json --slide N --slides-dir output/.../slides

# API不通・急ぎのとき：AI Studio / ChatGPT 用手順書を出力
python3 generate.py --engine manual
```

---

## 5. エンジン別の特性（重要）

| エンジン | 品質 | 安定性 | 備考 |
|---|---|---|---|
| `gemini31`（デフォルト） | ◎ | △ 混雑時503 | 深夜〜早朝が安定 |
| `gemini25` | △ 正方形・文字化け | ✅ | 緊急逃げ道のみ |
| `manual` | — | ✅ | AI Studio / ChatGPT 用手順書出力 |
| `imagen4` | ✕ 全滅 | ✅ | **使用禁止**（デザイン指示を無視し日本語も全滅） |

---

## 6. Git チェックポイント

| タグ | 状態 |
|---|---|
| `checkpoint/11-slides-before-15` | 11枚構成 |
| `checkpoint/15-slides-attack` | 15枚Attack構成 |
| `checkpoint/gemini25-migration` | gemini25移行確認 |
| `checkpoint/manual-session-complete` | AI Studio手動で15枚完成 |

```bash
git checkout checkpoint/11-slides-before-15  # 11枚構成に戻る
git checkout main                            # 最新に戻る
```

---

## 7. 触った主なファイル（把握用）

- **`prompts/slides.attack.prompt.md`**：文字数制限・タイポグラフィ契約・比較契約・語彙禁止ルール等を追加
- **`generate.py`**：`--engine` フラグ、`load_dotenv(override=True)`、`--engine manual` 時PNG検証スキップ
- **`product.yaml`**：講師情報をsatosan/providerで分離・desired_outcome修正・CTA修正
- **`docs/OPERATION-GUIDE.md`**：運用フロー（新設）
- **`cc-slides/slides/engine/`**：`generate.gemini31.js` / `generate.gemini25.js` / `generate.imagen4.js` / `generate.manual.js` を追加（cc-slides本体は無傷）

---

以上。不明点は **`CLAUDE.md`** と **`docs/OPERATION-GUIDE.md`** から辿ると安全です。
