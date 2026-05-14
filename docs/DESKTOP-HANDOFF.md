# デスクトップ版 Claude Code 引き継ぎメモ

このファイルは **同じリポジトリをデスクトップ版 Claude Code で開き直すとき**の現状まとめです。ここを読めば、前チャットの文脈なしで再開できます。

---

## 1. リポジトリの役割

| 項目 | 内容 |
|------|------|
| 場所 | `cc-bootcamp-pitch`（cc-slides の **薄い変換層**。cc-slides 本体は変更しない） |
| 入力 | `product.yaml` |
| 処理 | Claude（訴求検出 → スライド原稿 `image-design.json`）→ **cc-slides**（Gemini で PNG） |
| 出力 | `output/{output_name}_{日時}/` に `image-design.json`・`slides/slide-*.png` など |

詳細の正本一覧は **`CLAUDE.md`** の表を参照。

---

## 2. いまの `product.yaml` の要点（2026-05 時点）

- **`meta.sales_mode: attack`** … **15枚固定**の高テンポ構成（`prompts/slides.attack.prompt.md` を使用）
- **`meta.style: stripe`** … 純白＋ネイビー＋紫（参照スライドに合わせた指定）
- **`meta.positioning.primary_angle: beginner_safe`** … 手動指定（訴求検出 Step 1 はスキップ）
- **`meta.product_kind: info_education`**
- **`extra_sections`** … YAML に残っていても **attack では生成に使わない**（仕様）

Standard に戻す場合は `sales_mode` を削除または `standard` にし、訴求・スタイルは必要に応じて変更。

---

## 3. Attack ストーリー（15枚）の正本

- **`docs/STORY-SPEC.md` §5** … `attack_hook` 〜 `attack_decision` の順序・役割
- 価格4ゾーンは **`images[11]`（attack_price）** … Standard の `images[8]` と同じスロット意味（`docs/OUTPUT-SPEC.md`）

---

## 4. 直近の生成フォルダ（PNG 未完了の例）

次のフォルダは **Claude まで成功**し、**`image-design.json`（15枚分）と `detected_positioning.json` は存在**する一方、**`slides/` 内の PNG は Gemini 503 等で未生成（0枚）**の状態で止まっていた。

```
output/claude_code_7day_bootcamp_20260514_155423/
├── detected_positioning.json
├── image-design.json   ← この JSON を使って PNG だけ再試行できる
└── slides/             ← 空のままのときあり。再実行でここに slide-1.png … が出る
```

**注意:** マシン・ユーザー名が違えばパスは読み替えること。

---

## 5. デスクトップでやること（PNG を出す／再開）

### A. PNG だけ取り直す（Claude 課金なし・推奨）

```bash
cd /path/to/cc-slides
node slides/engine/generate.js \
  --design /path/to/cc-bootcamp-pitch/output/claude_code_7day_bootcamp_20260514_155423/image-design.json \
  --out /path/to/cc-bootcamp-pitch/output/claude_code_7day_bootcamp_20260514_155423
```

- `--out` は **`image-design.json` と同じディレクトリ**（`generate.py` と同じ）
- `cc-slides` のルートで `cwd` を取ること（`.env` の `GOOGLE_AI_API_KEY` は cc-slides 側）

### B. フルパイプラインからやり直す

```bash
cd /path/to/cc-bootcamp-pitch
python3 generate.py
```

- 新しい `output/..._日時/` ができる（Claude も再実行＝課金あり）
- 原稿だけ確認: `python3 generate.py --dry-run`

### C. 1枚ずつ分散再生成（503 が続くときの逃げ道）

```bash
cd /path/to/cc-bootcamp-pitch
DESIGN="output/claude_code_7day_bootcamp_20260514_155423/image-design.json"
SLIDES="output/claude_code_7day_bootcamp_20260514_155423/slides"
mkdir -p "$SLIDES"
for i in $(seq 1 15); do
  echo "=== slide $i ==="
  python3 regenerate_slide.py --design "$DESIGN" --slide "$i" --slides-dir "$SLIDES" || true
  [ "$i" -lt 15 ] && sleep 12
done
```

### D. ターミナルに出る「次の行動」

`generate.py` は cc-slides 実行後、**503 等をログから検知したとき**に短い **【次の行動】**（例: 数分後に再実行）を表示するようにしてある。

---

## 6. よくある失敗ログ

- **`503` / `Service Unavailable` / `high demand`** … Google 側の一時的な混雑やキャパシティ。時間を空けて **A または C** を再試行。
- **混雑「だけ」が原因とは限らない**（別 API キー・別モデル・時間帯で携帯の1枚は通る、など条件差はあり得る）。

---

## 7. Git のチェックポイント（任意）

15枚 Attack 化より前の状態に戻すタグ例:

```bash
git checkout checkpoint/11-slides-before-15
```

（リポジトリにタグが存在する場合のみ）

---

## 8. 触った／追加した主なもの（把握用）

- **`meta.sales_mode`**: `standard`（省略時） / `attack`（15枚固定）— `docs/INPUT-SPEC.md` 等
- **`prompts/slides.attack.prompt.md`** … Attack 専用プロンプト
- **`generate.py`** … `sales_mode` でプロンプト切替、枚数検証、cc-slides 後の **【次の行動】** 表示
- **`docs/STORY-SPEC.md`** … Standard §2 + Attack §5 など

---

以上。不明点は **`CLAUDE.md`** と **`docs/SCOPE-SPEC.md`** から辿ると安全です。
