# 出力仕様（OUTPUT-SPEC）— 正本

このプロジェクトの **出力の唯一の正本**。

出力には3層ある:

1. **層0**: 訴求検出結果 `detected_positioning.json`（透明性のための副産物）
2. **層1**: cc-slides の `image-design.json`（中間ファイル）
3. **層2**: PNG画像列（最終出力）

---

## 層0: detected_positioning.json（訴求検出結果）

訴求軸の検出結果を**透明性と再現性のため**出力ディレクトリに保存する。

### スキーマ

```json
{
  "primary_angle": "（POSITIONING-SPEC § 3 の key）",
  "secondary_angle": "（key または null）",
  "reasoning": "（検出根拠の3〜5文）"
}
```

| キー | 必須 | 制約 |
|------|------|------|
| `primary_angle` | ✅ | POSITIONING-SPEC.md ALLOWED_ANGLES 内 |
| `secondary_angle` | ✅ | 同上、または null |
| `reasoning` | ✅ | 検出根拠（手動オーバーライド時は「手動オーバーライド」と記載） |

出力先: `output/{商品名}_{YYYYMMDD}_{HHMMSS}/detected_positioning.json`（実行のたびに新規ディレクトリ）

---

## 層1: image-design.json（cc-slides 入力形式）

### トップレベル構造

```json
{
  "type": "series",
  "style_base": "stripe",
  "style_description": "（省略可）",
  "preset": "video-slide",
  "images": [ /* SlideObject の配列 */ ]
}
```

| キー | 必須 | 型 | 制約 |
|------|------|-----|------|
| `type` | ✅ | string | `"series"` 固定（複数枚） |
| `style_base` | ✅ | string | cc-slides の STYLES から（stripe等） |
| `style_description` | 任意 | string | スタイルの追加指示 |
| `preset` | ✅ | string | `video-slide`（16:9）など |
| `images` | ✅ | array of SlideObject | **standard**: 10枚 + 可変0〜5枚（計10〜15）。**attack**: **15枚固定**（`docs/STORY-SPEC.md` §5） |

### SlideObject

```json
{
  "purpose": "（必須・2〜3文で具体的に）",
  "text": {
    "main": "メインタイトル",
    "sub": "サブタイトル",
    "other": ["要素1", "要素2", ...]
  }
}
```

| キー | 必須 | 型 | 制約 |
|------|------|-----|------|
| `purpose` | ✅ | string | このスライドが果たす役割。**品質を決定的に左右する** |
| `text.main` | ✅ | string | Standard: 30字以内 / **Attack: 20字以内** |
| `text.sub` | 任意 | string | Standard: 40字以内 / **Attack: 30字以内** |
| `text.other` | ✅ | array of string | Standard: 0〜4項目・各60字以内 / **Attack: 0〜3項目・各15字以内** |

> **Attack モードは余白優先のポスター設計**のため、上記の通り字数を強く絞る。1スライド合計90字以内を目安。
> 例外:
> - `images[0,6,7,14]`（attack_hook / speed / future / decision）: タイポグラフィポスター契約のため `other` 最大1項目（0推奨）
> - `images[8]`（attack_compare）: 2ゾーン比較契約のため `other` 2項目必須・各20字以内（プレフィックス含む）
> - `images[11]`（attack_price）: 4ゾーン契約のため `other` 4項目必須・各25字以内まで許容
>
> 詳細は `prompts/slides.attack.prompt.md`。

#### images[8]（Standard・`price`）のレイアウト契約（再現性）

一般ルールに加え、**Standard モードの price（`images[8]`）** は `text` を **左・中央・右・下** の4ゾーンとして解釈する（詳細・例外は `prompts/slides.prompt.md`）。

| フィールド | 役割（順序固定） |
|-----------|-------------------|
| `text.main` | 投資・決断の一言（金額だけの main は禁止） |
| `text.sub` | **外注コストの共感**（数万〜数十万円など）。**`product.price` の数字は書かない**。最大40字（改行は含めない） |
| `text.other[0]` | **左列**：外注・相場の比較（LP / 自動化 / LINE 等） |
| `text.other[1]` | **中央**：未来想起・習得後の自分（「本プログラム：」のみのラベル見出しは禁止） |
| `text.other[2]` | **右列**：**月々・分割を最上行**にし、その下に税抜・税込（`product.price` 由来）。同一要素内で `\n` 改行可 |
| `text.other[3]` | **下段**：✅ 付きの安心要素（1on1・フォロー・未経験OK 等、YAML / offer と整合） |

#### images[11]（Attack・`attack_price`）のレイアウト契約

**Attack モード**では、価格提示スライドは **`images[11]`**。**上表のスロット意味と同一**（`prompts/slides.attack.prompt.md`）。`beginner_safe` 等の price 上書きルールも **index 11 に適用**。

#### images[12]（Attack・`attack_value`）

**4ゾーン price 契約は適用しない。** 価格正当化・投資対効果を **巨大 `text.main` + 短い `sub` + `other` は最大2要素** でポスター的にまとめる（詳細は `prompts/slides.attack.prompt.md`）。

### purpose 生成ルール

cc-slides の品質は `purpose` の具体性で決まる。本プロジェクトでは Claude が以下のテンプレで生成する:

```
{section}スライド。{達成すべき心理状態}を作る。{レイアウト指示}。{視覚的特徴}。
```

例: `"problem セクション。「自分ごとかもしれない」と気づかせる。3つの具体シーンを横並びカード型で配置。各シーンにシンプルな線画アイコンを添える。"`

詳細は `prompts/slides.prompt.md` を参照。

### section と SlideObject の対応

#### Standard（`meta.sales_mode` 省略 or `standard`）

STORY-SPEC.md §2 の10セクション + extra に対応する `images` の順序固定:

| index | section（内部管理） | image-design.json上の対応 |
|-------|-------------------|--------------------------|
| 0  | problem        | images[0] |
| 1  | empathy        | images[1] |
| 2  | risk           | images[2] |
| 3  | market         | images[3] |
| 4  | solution       | images[4] |
| 5  | differentiator | images[5] |
| 6  | trust          | images[6] |
| 7  | offer          | images[7] |
| 8  | price          | images[8] |
| 9  | cta            | images[9] |
| 10〜14 | extra（任意） | images[10〜14] |

#### Attack（`meta.sales_mode: attack`）

STORY-SPEC.md §5 の15セクション。**常に15要素**。

| index | section（内部管理） |
|-------|---------------------|
| 0〜14 | `attack_hook` … `attack_decision`（§5.1 の表に同順） |

cc-slides 自体は section の概念を持たないため、内部管理のみ。

---

## 層2: PNG画像列（最終出力）

### 出力先

```
output/{output_name}_{YYYYMMDD}_{HHMMSS}/slides/slide-1.png, slide-2.png, ...
```

- `output_name`: `meta.output_name` または `product.name` の正規化
- ディレクトリは自動作成
- **`{YYYYMMDD}_{HHMMSS}` を付けて実行のたびに新規ディレクトリ**（上書き比較用）

### ファイル形式

- PNG（cc-slides エンジンが生成）
- 解像度: preset により決定
  - `video-slide`: 16:9（1920×1080px）
  - `thumbnail`: 16:9（1920×1080px、サムネ向け）
  - `sns-square`: 1:1
  - `sns-story`: 9:16

### 枚数

- **standard**: 最小10、最大15
- **attack**: **15のみ**

---

## 検証ルール（generate.py が確認）

### 生成前（中間JSON生成後・cc-slides 呼び出し前）

1. `images` 配列: **standard** なら10〜15要素、**attack** なら**15要素ちょうど**
2. 各 image に `purpose`, `text.main` が空でない
3. `text.other` が4項目以下
4. `style_base` が cc-slides の STYLES に存在する値

### 生成後（cc-slides 完了後）

1. 出力ディレクトリに期待枚数のPNGが揃っている
2. 各PNGのサイズが0でない

検証失敗時は具体的なエラーメッセージで停止。

---

## 仕様変更時のルール

1. 本ファイルを最初に更新する
2. 影響範囲:
   - `prompts/slides.prompt.md` / `prompts/slides.attack.prompt.md`: purpose生成テンプレ
   - `generate.py`: 検証ロジック・`sales_mode`・section→image マッピング
   - cc-slides 本体への影響有無を確認（あれば別議論）
