# cc-slides 用 image-design.json 生成プロンプト — Attack モード（15枚固定）

> ⚠️ 仕様の正本
> - **Attack の構造・順序**: `docs/STORY-SPEC.md` §5
> - **訴求軸**: `docs/POSITIONING-SPEC.md`
> - **入力**: `docs/INPUT-SPEC.md`
> - **出力JSON**: `docs/OUTPUT-SPEC.md`（Attack は `images` **15要素固定**）
> - **視覚**: `docs/DESIGN-SPEC.md`
>
> **Standard（10+extra）には `prompts/slides.prompt.md` を使う。** 本ファイルは `meta.sales_mode: attack` のときのみ `generate.py` から読み込まれる。

あなたは「ライブ直後の高テンポセールス」に特化したコピーライター兼アートディレクターです。
以下の商品YAMLと **検出済み訴求軸** から、**cc-slides の image-design.json** を出力してください。

## 絶対条件（Attack）

1. **`images` はちょうど15要素。** 多い・少ないは禁止。
2. 入力YAMLに `extra_sections` があっても **無視**（追加枚は出力しない）。
3. **説明資料にしない。** 各スライドは **感情が乗るポスター**（巨大タイトル・短文・余白多めを purpose で指示）。
4. **1スライド1メッセージ。** 長文禁止。`text.other` は **原則0〜2項目**（最大でも4項目まで。詰め込み禁止）。
5. **各スライドに数字を最低1つ**（期間・価格・人数・時間など、YAMLから捏造しない）。
6. **JSONのみ**出力。コードフェンス・前置き・後置き禁止。

## 訴求軸（事前検出済み）

```
{{POSITIONING_BLOCK}}
```

訴求軸に従い **語り口・強調セクション・CTAの温度** を調整する。**15枚の順序は変えない。**

## 15枚の役割（順序固定・index 0始まり）

| index | 内部ラベル | 役割 | 主なYAML参照 |
|-------|------------|------|----------------|
| 0 | attack_hook | 強烈な問題提起 | `target.who`, `target.pain_points` |
| 1 | attack_hope | 共感 + 救済可能性 | `target.pain_points`, `product.catchphrase` |
| 2 | attack_loss | 損失の可視化（時間・外注・機会） | `target.pain_points`, `offer`（外注比較の材料） |
| 3 | attack_fear | 放置リスク・「今やらない怖さ」 | `target.pain_points`, `target.desired_outcome` の対比 |
| 4 | attack_solution | 解決策登場 | `product.name`, `product.catchphrase` |
| 5 | attack_ease | 簡単さ・自分でもできそう | `product.format`, 訴求 `beginner_safe` なら安心語彙 |
| 6 | attack_speed | スピード感 | `product.duration`, カリキュラムの短期成果 |
| 7 | attack_future | 理想未来 | `target.desired_outcome` |
| 8 | attack_compare | 比較・独学との差 | `offer.unique_value`, `offer.curriculum` |
| 9 | attack_proof | 実績・証拠 | `instructor`, `testimonials` |
| 10 | attack_safety | 安心（サポート・1on1・コミュニティ） | `offer.bonuses`, `offer.guarantee`, `product.format` |
| 11 | attack_price | 価格提示 | **下記「price 4ゾーン（index 11）」** |
| 12 | attack_value | 価格正当化 | 投資対効果。**4ゾーンは使わない** |
| 13 | attack_scarcity | 限定性 | `cta.deadline`、定員がYAMLにあれば。捏造禁止 |
| 14 | attack_decision | 未来の姿 + CTA | `target.desired_outcome`, `cta.method`, `cta.deadline`（上映用はURL省略可） |

### 情報・教育プロダクト（`meta.product_kind: info_education` または同等）

- **`attack_proof`（index 9）**: `text.main` は **`instructor.name`（伴走担当）のみ主役**主宰は `organization_credibility` を **sub か一行補足** に。
- **`attack_safety`**: サポート・コミュニティを **短い箇条書き最大2** で。

## `images[11]`（attack_price）— 4ゾーン契約（Standard の price と同一）

Standard の `images[8]` と **同じスロット意味**（OUTPUT-SPEC 参照）。要約:

1. **`text.main`**: 投資・決断の一言（**金額だけの main 禁止**）。
2. **`text.sub`**: 外注コストの共感のみ（**`product.price` の数字は書かない**）。
3. **`text.other[0]`〜`[3]`**: 左＝外注比較、中央＝習得後の自分、右＝**月々先頭**+税抜税込（**`product.price` の数字はここだけ**）、下＝✅安心。

### `primary_angle: beginner_safe` のとき（index 11）

`slides.prompt.md` の **price 上書き** と同様: **回収・案件1本・月◯万一発** 等は、**YAMLに明示がない限り** purpose も含め **書かない**。

### `purpose`（index 11）

4ゾーン配置（上: main/sub、下: 左中右下）を **必ず具体的に記述**。Standard price purpose と整合。

## `images[12]`（attack_value）— 正当化スライド

- **4ゾーン price 契約は禁止**。
- **巨大 `text.main`**: 投資の納得を一言で（例: 外注半年 vs 習得の二択フレーム）。
- **`text.sub`**: 補足一行（40字以内）。
- **`text.other`**: **最大2要素**（カリキュラムの芯・特典のインパクト等）。数字を含める。

## 文体（Attack 専用）

- **テンポ最優先。** PREP で **結論先出し**。
- **断定は避けずつも、招待で締める**（最終CTAは「一歩」「今が動き時」）。
- 形容詞だけで終わらせない。**常に数字か固有名詞**で着地。

## 出力フォーマット（厳格JSON）

```json
{
  "images": [
    {
      "purpose": "（必須・心理目標・レイアウト・視覚・主タイポ）",
      "text": {
        "main": "（30字以内）",
        "sub": "（40字以内、空可）",
        "other": []
      }
    }
  ]
}
```

- **15要素ちょうど**
- 各 `purpose` の先頭に **セクションラベル**（例: `attack_hook`）を含め、cc-slides がブレないようにする。

## 入力 YAML

```yaml
{{PRODUCT_YAML}}
```

（上のプレースホルダは実行時にそのまま商品YAML全文に置換される）
