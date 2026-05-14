# ストーリー仕様（STORY-SPEC）— 正本

このプロジェクトの **「売れる構造」そのものの唯一の正本**。

セクション構成・順序・心理導線の変更は、必ず本ドキュメントを最初に更新する。

---

## 1. ストーリーの目的

- 読み手の心理状態を段階的に変化させること
- セールス導線を再現可能にすること

### セールスモード（`meta.sales_mode`）

| 値 | 省略時 | 枚数 | 正本 |
|----|--------|------|------|
| `standard` | ✅ 既定 | 10枚 + `extra_sections` 最大5枚（計10〜15） | 下記 §2 |
| `attack` | | **15枚固定** | 下記 §5 |

`attack` のとき **`extra_sections` は入力にあっても生成では使わない**（枚数・心理導線を固定するため）。

### 訴求軸との関係

- **Standard（§2）**: **10セクションの順序は普遍**。各セクションの **内容・語り口・強調点・CTA** は、`docs/POSITIONING-SPEC.md` の訴求軸（`primary_angle`）で変わる。
- **Attack（§5）**: **15枚の順序は普遍**（ライブ直後向けの高テンポ導線）。語り口・強調点は同じく訴求軸で調整する。

```
順序 → STORY-SPEC（モードごとに不変）
内容・トーン・CTA → POSITIONING-SPEC × STORY-SPEC（訴求軸で動的調整）
```

---

## 2. Standard モード — 10ステージ構造（順序固定）

| id | section | 役割 | 達成すべき心理状態 |
|----|---------|------|-------------------|
| 1  | `problem`        | 問題提起     | 「自分ごとかもしれない」 |
| 2  | `empathy`        | 共感         | 「わかる」 |
| 3  | `risk`           | 危機提示     | 「このままだとまずい」 |
| 4  | `market`         | 市場変化     | 「時代が変わっている」 |
| 5  | `solution`       | 解決策提示   | 「それなら解決できそう」 |
| 6  | `differentiator` | 差別化       | 「他とは違う」 |
| 7  | `trust`          | 信頼構築     | 「この人なら信じられる」 |
| 8  | `offer`          | 提供価値     | 「かなり得かもしれない」 |
| 9  | `price`          | 価格処理     | 「払える理由がある」 |
| 10 | `cta`            | 行動喚起     | 「今動こう」 |

---

## 3. 各セクションの構造ルール

### 出力の必須3要素

各セクションは **`title` / `subtitle` / `bullets`** を持つ:

- `title`: 30字以内、空文字禁止（cc-slides の `text.main`）
- `subtitle`: 40字以内、省略可（cc-slides の `text.sub`）
- `bullets`: 0〜4項目、各60字以内（cc-slides の `text.other`）

### 各セクションの内容ガイド

| section | title | subtitle | bullets |
|---------|------|---------|---------|
| problem | 「最近こんなことありませんか？」系の問いかけ | 違和感の本質 | 具体シーン3つ |
| empathy | 「実はこう感じている人がほとんど」 | 共感メッセージ | 感情語に翻訳した痛み3〜4 |
| risk | 「このまま放置すると…」 | 時間軸を含む警告 | 失われるもの3つ |
| market | 不可逆な時代変化 | 数字を含む状況 | 「数字 + 出来事」3つ |
| solution | 解決策の核心 | サービス名 | なぜ効くか3つ |
| differentiator | 他との違い | 競合との対比 | 独自要素3つ |
| trust | 講師名 | 肩書き・経歴 | 実績 + 受講生事例3つ |
| offer | 「あなたが得られるもの」 | カリキュラム概要 | 提供物・特典3〜4 |
| price | 「ブートキャンプ詳細」 | 価格を1行 | 期間・特典・保証3つ |
| cta | 行動喚起 | 締切メッセージ | 方法・締切・URL |

### 必須要素

- **数字**: 各スライドに最低1つ
- **固有名詞**: 抽象を避けるための具体
- **具体シーン**: 「業務効率化」ではなく「週8時間→30分」

### 禁止事項

- 抽象論のみ
- 形容詞だけの表現
- 1スライドに2メッセージ以上
- 前後セクションの心理状態を無視した飛躍

---

## 4. ストーリー整合性ルール

| 遷移 | 接続のルール |
|------|------------|
| problem → empathy   | 個別シーン → 普遍的感情 |
| empathy → risk      | 現在の感情 → 未来の損失 |
| risk → market       | 内側の不安 → 外側の事実 |
| market → solution   | 課題の正当化 → 救いの提示 |
| solution → differentiator | 「解ける」 → 「うちで解く理由」 |
| differentiator → trust | 「違う」 → 「だから信じられる」 |
| trust → offer       | 信頼 → 期待 |
| offer → price       | 価値提示後に価格 |
| price → cta         | 「払える理由」 → 「今やる理由」 |

---

## 5. Attack モード — 15枚固定（エッセンシャル・アタック）

**目的は情報量増加ではない。** 1枚あたり **1感情・1衝撃・1決断圧** を優先し、**不安 → 希望 → 証拠 → 決断** を高速でつなぐ。スライドは説明資料ではなく **感情が乗るポスター** として扱う（`docs/OUTPUT-SPEC.md` の JSON 制約内で短文・大タイポ・余白多めを指示）。

### 5.1 15ステージ一覧（順序固定・index 0始まり）

| # | index | section（内部管理） | 役割 | 達成したい感情 |
|---|-------|---------------------|------|----------------|
| 1 | 0 | `attack_hook` | 強烈な問題提起 | 不安・焦り |
| 2 | 1 | `attack_hope` | 共感 + 救済可能性 | 希望 |
| 3 | 2 | `attack_loss` | 損失の可視化（時間・外注・機会） | 危機感 |
| 4 | 3 | `attack_fear` | 放置リスク、「今やらない怖さ」 | 恐怖 |
| 5 | 4 | `attack_solution` | 解決策登場 | 期待 |
| 6 | 5 | `attack_ease` | 簡単さ（自分でもできそう） | 安心・手が届く感 |
| 7 | 6 | `attack_speed` | スピード感（短期・即実践） | 焦りの反転・勢い |
| 8 | 7 | `attack_future` | 理想未来の想起 | 憧れ・高揚 |
| 9 | 8 | `attack_compare` | 比較・独学との差 | 納得（論理は最小） |
| 10 | 9 | `attack_proof` | 実績・証拠 | 信頼 |
| 11 | 10 | `attack_safety` | 安心材料（サポート・1on1・コミュニティ等） | 不安除去 |
| 12 | 11 | `attack_price` | 価格提示（判断の開始） | 判断モード |
| 13 | 12 | `attack_value` | 価格正当化（投資対効果・比較フレーム） | 「安い／払える」 |
| 14 | 13 | `attack_scarcity` | 限定性（締切・定員・今決める理由） | 緊張 |
| 15 | 14 | `attack_decision` | 未来の姿 + CTA | 高揚・決断 |

### 5.2 `attack_price`（`images[11]`）のレイアウト

Standard の **`images[8]`（price）と同一の4ゾーン契約** を適用する（`docs/OUTPUT-SPEC.md`・`prompts/slides.attack.prompt.md` 参照）。`beginner_safe` 時の price 上書き（回収コピー禁止等）も **同じルールを index 11 に適用**。

### 5.3 `attack_value`（`images[12]`）

**4ゾーンの price 契約は使わない。** 投資の納得・外注比較・カリキュラムの厚みなどを **巨大 main + 短い sub + `other` は最大2要素** でポスター的にまとめる。

### 5.4 Attack モードの整合性（抜粋）

| 遷移 | 接続のルール |
|------|------------|
| attack_hook → attack_hope | 刺さった痛み → 「それでも変われる」空気 |
| attack_loss → attack_fear | 損失の事実 → 行動しないことの怖さ |
| attack_fear → attack_solution | 谷底 → 一本の光（商品） |
| attack_solution → attack_ease → attack_speed → attack_future | 期待 → ハードル低下 → テンポ → 未来像 |
| attack_compare → attack_proof → attack_safety | 比較で納得 → 証拠 → 不安の最終処理 |
| attack_price → attack_value → attack_scarcity → attack_decision | 判断開始 → 正当化 → 今決める理由 → 未来 + 行動 |

---

## 6. ストーリー変更時のルール

1. 本ファイルを最初に更新する
2. 影響範囲:
   - `docs/OUTPUT-SPEC.md`: section 許可値・枚数・index 契約
   - `docs/HEARING-SPEC.md`: ヒアリング順序とフィールドマッピング
   - `docs/INPUT-SPEC.md`: 各セクションが必要とする入力フィールド
   - `prompts/slides.prompt.md`（Standard） / `prompts/slides.attack.prompt.md`（Attack）
   - `generate.py`: 検証・`sales_mode`・プロンプトパス切替

---

## 7. 責務整理

| ファイル | 責務 |
|---------|------|
| **STORY-SPEC.md（本ドキュメント）** | 構造・順序・心理導線・各セクションの役割 |
| `prompts/slides.prompt.md` | Standard: 文体・トーン・purpose生成 |
| `prompts/slides.attack.prompt.md` | Attack: 文体・トーン・purpose生成 |
| `docs/OUTPUT-SPEC.md` | JSONスキーマ・section許可値 |
| `docs/INPUT-SPEC.md` | 各セクションが必要とする入力フィールド |
| `docs/HEARING-SPEC.md` | 各セクションを埋めるための情報取得方法 |
| `docs/DESIGN-SPEC.md` | 視覚構造（cc-slides の style 選択を含む） |
