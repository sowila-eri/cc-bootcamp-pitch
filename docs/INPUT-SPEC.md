# 入力仕様（INPUT-SPEC）— 正本

このプロジェクトの **入力YAMLの唯一の正本**。

---

## 全体構造

```yaml
meta:        # 任意。スタイル・出力名の制御
product:     # 必須。商品の核
target:      # 必須。誰に・どんな痛み・どうなりたいか
offer:       # 必須。提供価値・カリキュラム・特典
testimonials: # 任意（強く推奨）
instructor:  # 必須
cta:         # 必須
extra_sections: # 任意
```

---

## フィールド詳細

### `meta`（任意）

| キー | 必須 | 型 | 制約 | 使われ方 |
|------|------|-----|------|---------|
| `meta.style` | 任意 | string | cc-slides の STYLES から1つ（`stripe` / `apple` / `google` / `mckinsey` / `notion` / `figma` / `canva` / `netflix` / `nike` / `muji`） | 省略時 `stripe` |
| `meta.preset` | 任意 | string | `video-slide` / `thumbnail` / `sns-square` / `sns-story` | 省略時 `video-slide`（16:9） |
| `meta.output_name` | 任意 | string | 出力ディレクトリ名 | 省略時 `product.name` から自動生成 |
| `meta.positioning.primary_angle` | 任意 | string | POSITIONING-SPEC.md の許可値 | 指定があれば**自動検出をスキップ**して固定使用 |
| `meta.positioning.secondary_angle` | 任意 | string | 同上 | 同上 |
| `meta.product_kind` | 任意 | string | `info_education` のみ定義済み（オンライン講座・ブートキャンプ・デジタルコンテンツ等）。省略可 | 指定時、Standard で `slides.prompt.md` が **trust（伴走担当者主役）** を優先 |
| `meta.sales_mode` | 任意 | string | `standard` / `attack` のみ | 省略時 `standard`。`attack` のとき **15枚固定**（`prompts/slides.attack.prompt.md`）。**`extra_sections` は生成に使わない**（入力に残っていても無視） |

> 📌 訴求軸（positioning）は通常 **ヒアリング情報から自動検出** される（POSITIONING-SPEC.md）。
> `meta.positioning.*` は手動オーバーライド用で、**通常は省略推奨**。

### `product`（必須）

| キー | 必須 | 型 | 制約 | 使われ方 |
|------|------|-----|------|---------|
| `product.name` | ✅ | string | 30字以内推奨 | solution / price のサブタイトル / 出力名 |
| `product.catchphrase` | ✅ | string | 40字以内 | solution のタイトル素材 |
| `product.price` | ✅ | string | 表示用文字列 | price のサブタイトル |
| `product.duration` | ✅ | string | 受講期間・形式 | price の bullets |
| `product.format` | ✅ | string | 受講形式 | price / offer |

### `target`（必須）

| キー | 必須 | 型 | 制約 | 使われ方 |
|------|------|-----|------|---------|
| `target.who` | ✅ | string | ターゲット像1文 | problem / empathy のトーン決定 |
| `target.pain_points` | ✅ | list[string] | 3〜5項目 | problem / empathy / risk |
| `target.desired_outcome` | ✅ | string | 受講後の理想像。**「システム」「自動化」「スキル」など具体語で書く。「用事」「もの」などの曖昧語は禁止** | offer の中核素材 |

### `offer`（必須）

| キー | 必須 | 型 | 制約 | 使われ方 |
|------|------|-----|------|---------|
| `offer.unique_value` | ✅ | string | 競合との差別化1文 | differentiator の核 |
| `offer.curriculum` | ✅ | list[string] | 3〜6項目、各40字以内 | offer の bullets |
| `offer.bonuses` | ✅ | list[string] | 2〜5項目 | offer / price |
| `offer.guarantee` | 任意 | string | 「30日返金保証」など | price の最後の押し |

### `testimonials`（任意・強く推奨）

| キー | 必須 | 型 | 使われ方 |
|------|------|-----|---------|
| `testimonials[].name` | ✅ | string | trust で混ぜる |
| `testimonials[].result` | ✅ | string | trust の bullets |

### `instructor`（必須）

| キー | 必須 | 型 | 使われ方 |
|------|------|-----|---------|
| `instructor.name` | ✅ | string | trust の **巨大タイトル（主役の名前）** |
| `instructor.background` | ✅ | string | trust のサブタイトル |
| `instructor.achievements` | ✅ | list[string] | **講師本人の実績のみ**。2項目以内・数字か固有名詞で着地 |
| `instructor.provider.name` | 任意 | string | コンテンツ提供元の名前（講師と別人の場合） |
| `instructor.provider.role` | 任意 | string | 提供元の役割（例：「コンテンツ・事業の提供元」） |
| `instructor.provider.credibility` | 任意 | string | 提供元の実績（例：「教育事業で6,000名規模の運営実績」） |

> ⚠️ **混在禁止ルール**: `instructor.achievements` には**講師本人の実績だけ**を書く。提供元（主宰・運営会社）の実績は必ず `instructor.provider` に分離する。混在するとスライドで誰の実績か分からなくなる。

`meta.product_kind: info_education` のとき、**`instructor.name` は「実際に受講中に伴走・指導する人」**に置く。主宰・運営の名前は **`instructor.provider`** に分離する（必須）。

### `cta`（必須）

| キー | 必須 | 型 | 使われ方 |
|------|------|-----|---------|
| `cta.deadline` | ✅ | string | cta の bullets |
| `cta.method` | ✅ | string | cta の bullets |
| `cta.url` | ✅ | string (URL) | cta の bullets |

### `extra_sections`（任意）

| キー | 必須 | 型 | 制約 | 使われ方 |
|------|------|-----|------|---------|
| `extra_sections[].title` | ✅ | string | 30字以内 | id 11以降 |
| `extra_sections[].bullets` | ✅ | list[string] | 1〜4項目、各60字以内 | id 11以降 |

最大5枚まで。**`meta.sales_mode: attack` のときは生成に使わない**（仕様上スキップ）。

---

## ヒアリング質問テンプレ

> 「どう聞くか」の正本は `docs/HEARING-SPEC.md`

Q1: 商品の核（product）
Q2: ターゲット（target）
Q3: オファー（offer）
Q4: 信頼の証拠（testimonials + instructor）
Q5: 申込導線（cta）
Q6: 追加スライド（extra_sections・任意・**attack 時は生成に未使用**）
Q6.5: ストーリーの立ち方（meta.sales_mode — standard / attack）
Q7: スタイル（meta.style — stripe / apple / mckinsey 等）

---

## 検証ルール

最低限以下が埋まっていないと生成しない:

- `product.name`, `product.catchphrase`, `product.price`
- `target.who`, `target.pain_points`（3項目以上）, `target.desired_outcome`
- `offer.unique_value`, `offer.curriculum`（3項目以上）, `offer.bonuses`
- `instructor.name`, `instructor.background`, `instructor.achievements`
- `cta.deadline`, `cta.method`, `cta.url`

---

## 仕様変更時のルール

1. 本ファイルを最初に更新する
2. 影響範囲: product.example.yaml / prompts / generate.py / SKILL.md
