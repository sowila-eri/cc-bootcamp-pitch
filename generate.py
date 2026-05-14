"""
cc-bootcamp-pitch — 画像版 販売スライド生成

YAML → 訴求検出（Claude） → スライド原稿生成（Claude） → cc-slides で画像生成

仕様の正本:
  - スコープ: docs/SCOPE-SPEC.md
  - 入力YAML仕様: docs/INPUT-SPEC.md
  - 出力（中間JSON / PNG）仕様: docs/OUTPUT-SPEC.md
  - ストーリー構造: docs/STORY-SPEC.md
  - 訴求軸の定義辞書: docs/POSITIONING-SPEC.md
  - デザイン: docs/DESIGN-SPEC.md
  - 訴求検出プロンプト: prompts/detect_positioning.prompt.md
  - スライド生成プロンプト: prompts/slides.prompt.md（standard）/ prompts/slides.attack.prompt.md（attack）

このファイルは仕様の実装に責務を限定する。仕様変更時は正本を先に更新すること。

本スクリプトは cc-slides を subprocess で呼ぶ。**cc-slides リポジトリ本体は変更しない。**
探索順序は **従来どおり親ディレクトリの ../cc-slides を優先**（既存開発環境を壊さない）。無いときのみ vendor 同梱を参照する。
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import yaml
from anthropic import Anthropic
from dotenv import load_dotenv

ROOT = Path(__file__).parent
SLIDES_PROMPT_STANDARD_PATH = ROOT / "prompts" / "slides.prompt.md"
SLIDES_PROMPT_ATTACK_PATH = ROOT / "prompts" / "slides.attack.prompt.md"
DETECT_PROMPT_PATH = ROOT / "prompts" / "detect_positioning.prompt.md"
OUTPUT_DIR = ROOT / "output"
DEFAULT_INPUT = ROOT / "product.yaml"

# 画像生成エンジン選択。cc-slides 配下の新規ファイルを切替で呼び分ける。
#
# 推奨フロー: gemini31 → 失敗スライドは regenerate_slide.py → それでも駄目なら manual
#
# - gemini31: gemini-3.1-flash-image-preview（推奨・日本語◎・16:9◎・混雑時503あり）
# - gemini25: gemini-2.5-flash-image（安定だが正方形固定・日本語文字化け。緊急逃げ道）
# - gemini3:  gemini-3-pro-image-preview（旧プレビュー・503頻発・非推奨）
# - manual:   AI Studio 用日本語手順書を出力（API完全不通時の最終手段）
# - imagen4:  imagen-4.0-fast-generate-001（速いが日本語・デザイン指示が全滅。このプロジェクト不向き・使用禁止）
ENGINE_FILES = {
    "gemini31": "generate.gemini31.js",
    "gemini25": "generate.gemini25.js",
    "gemini3": "generate.js",
    "manual": "generate.manual.js",
    "imagen4": "generate.imagen4.js",  # ⚠️ 非推奨：日本語テキスト全滅・プロンプト指示を無視する
}
DEFAULT_ENGINE = "gemini31"


def _resolve_cc_slides(engine_file: str = "generate.js") -> tuple[Path, Path]:
    """cc-slides ルートと指定エンジンのパス。**既存運用優先**: 親隣 ../cc-slides → 無ければ vendor/cc-slides"""
    sibling = ROOT.parent / "cc-slides"
    bundled = ROOT / "vendor" / "cc-slides"
    sibling_engine = sibling / "slides" / "engine" / engine_file
    bundled_engine = bundled / "slides" / "engine" / engine_file

    if sibling_engine.is_file():
        return sibling, sibling_engine
    if bundled_engine.is_file():
        return bundled, bundled_engine
    # エラー文言用に従来パスを返す（未配置でもよい）
    return sibling, sibling_engine


CC_SLIDES, CC_ENGINE = _resolve_cc_slides(ENGINE_FILES[DEFAULT_ENGINE])

# STORY-SPEC.md §2（standard）と同期。検証は枚数中心（Claude が section 名を返さないため）。
REQUIRED_SECTIONS_STANDARD = [
    "problem", "empathy", "risk", "market", "solution",
    "differentiator", "trust", "offer", "price", "cta",
]
MAX_EXTRA = 5
ATTACK_IMAGE_COUNT = 15

ALLOWED_SALES_MODES = frozenset({"standard", "attack"})
DEFAULT_SALES_MODE = "standard"

# DESIGN-SPEC.md § 3 と同期。cc-slides の STYLES と完全一致させる。
ALLOWED_STYLES = {
    "stripe", "apple", "google", "mckinsey", "notion",
    "figma", "canva", "netflix", "nike", "muji",
}
DEFAULT_STYLE = "stripe"
ALLOWED_PRESETS = {"video-slide", "thumbnail", "sns-square", "sns-story"}
DEFAULT_PRESET = "video-slide"

# POSITIONING-SPEC.md § 3 と同期。変更時は正本を先に更新すること。
ALLOWED_ANGLES = {
    "side_business", "efficiency", "early_adopter", "beginner_safe",
    "skill_acquisition", "career_change", "authority", "community",
}
DEFAULT_ANGLE = "efficiency"  # 判定不能時のフォールバック（POSITIONING-SPEC § 4.3）


def resolve_sales_mode(meta: dict) -> str:
    """INPUT-SPEC: meta.sales_mode は standard / attack。省略時 standard。"""
    if not meta:
        return DEFAULT_SALES_MODE
    raw = meta.get("sales_mode")
    if raw is None or raw == "":
        return DEFAULT_SALES_MODE
    if not isinstance(raw, str):
        print(f"⚠️  meta.sales_mode が文字列ではありません: {raw!r} → {DEFAULT_SALES_MODE}")
        return DEFAULT_SALES_MODE
    key = raw.strip().lower()
    if key in ALLOWED_SALES_MODES:
        return key
    print(f"⚠️  不明な meta.sales_mode={raw!r} → {DEFAULT_SALES_MODE} として扱います")
    return DEFAULT_SALES_MODE
def load_product(path: Path) -> dict:
    if not path.exists():
        sys.exit(f"❌ 入力ファイルが見つかりません: {path}\n   product.example.yaml をコピーして作ってください")
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def call_claude(prompt: str, label: str, max_tokens: int = 8000) -> dict:
    """Claude API を呼んで JSON を返す。コードフェンスは自動で剥がす。"""
    client = Anthropic()
    model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6")
    print(f"🤖 Claude API 呼び出し中（{label} / model: {model}）...")
    msg = client.messages.create(
        model=model,
        max_tokens=max_tokens,
        messages=[{"role": "user", "content": prompt}],
    )
    text = msg.content[0].text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except json.JSONDecodeError as e:
        sys.exit(f"❌ Claudeの応答がJSONとして解釈できませんでした（{label}）: {e}\n--- 応答 ---\n{text[:500]}")


def detect_positioning(product_yaml_text: str) -> dict:
    """ヒアリング情報から訴求軸を検出（POSITIONING-SPEC.md § 4）"""
    template = DETECT_PROMPT_PATH.read_text(encoding="utf-8")
    prompt = template.replace("{{PRODUCT_YAML}}", product_yaml_text)
    result = call_claude(prompt, label="positioning detection", max_tokens=1000)

    primary = result.get("primary_angle")
    secondary = result.get("secondary_angle")
    if primary not in ALLOWED_ANGLES:
        print(f"⚠️  primary_angle={primary} が許可値外。{DEFAULT_ANGLE} にフォールバック")
        primary = DEFAULT_ANGLE
        result["primary_angle"] = primary
    if secondary is not None and secondary not in ALLOWED_ANGLES:
        print(f"⚠️  secondary_angle={secondary} が許可値外。null に置換")
        secondary = None
        result["secondary_angle"] = None
    return result


def build_positioning_block(detected: dict) -> str:
    """slides.prompt.md の {{POSITIONING_BLOCK}} に差し込むテキスト"""
    primary = detected.get("primary_angle")
    secondary = detected.get("secondary_angle") or "（なし）"
    reasoning = detected.get("reasoning", "（reasoning なし）")
    return (
        f"primary_angle: {primary}\n"
        f"secondary_angle: {secondary}\n"
        f"reasoning: {reasoning}"
    )


def build_slides_prompt(product_yaml_text: str, detected: dict, sales_mode: str) -> str:
    """slides プロンプトに商品情報と訴求軸を差し込む（モードでテンプレ切替）"""
    path = SLIDES_PROMPT_ATTACK_PATH if sales_mode == "attack" else SLIDES_PROMPT_STANDARD_PATH
    if not path.is_file():
        sys.exit(f"❌ プロンプトが見つかりません: {path}")
    template = path.read_text(encoding="utf-8")
    prompt = template.replace("{{PRODUCT_YAML}}", product_yaml_text)
    prompt = prompt.replace("{{POSITIONING_BLOCK}}", build_positioning_block(detected))
    return prompt


def validate_images(images: list, sales_mode: str) -> None:
    """OUTPUT-SPEC.md「検証ルール（生成前）」— sales_mode で枚数ルール切替"""
    if not isinstance(images, list) or not images:
        sys.exit("❌ images が空または配列ではありません")

    if sales_mode == "attack":
        if len(images) != ATTACK_IMAGE_COUNT:
            sys.exit(
                f"❌ attack モードでは images は {ATTACK_IMAGE_COUNT} 要素必須です（現状: {len(images)}）"
            )
    else:
        if len(images) < 10:
            sys.exit(f"❌ 必須セクションが不足: {len(images)}件のみ（10件必要）")
        if len(images) > 10 + MAX_EXTRA:
            print(f"⚠️  extra が多すぎます。{MAX_EXTRA}件までに切り詰めます")
            del images[10 + MAX_EXTRA:]

    for i, img in enumerate(images):
        if not isinstance(img, dict):
            sys.exit(f"❌ images[{i}] がオブジェクトではありません")
        if not img.get("purpose"):
            sys.exit(f"❌ purpose が空 (index={i})")
        text = img.get("text") or {}
        if not text.get("main"):
            sys.exit(f"❌ text.main が空 (index={i})")
        other = text.get("other", []) or []
        if len(other) > 4:
            print(f"⚠️  images[{i}].text.other が5項目以上。4項目に切り詰めます")
            text["other"] = other[:4]

    print(f"✅ 検証OK: {len(images)} 枚")


def safe_name(name: str) -> str:
    name = re.sub(r"[^\w\-_.あ-んア-ン一-龥]", "_", name)
    return name[:60] or "pitch"


def write_design_json(images: list, style: str, preset: str, design_path: Path) -> None:
    design = {
        "type": "series",
        "style_base": style,
        "preset": preset,
        "images": images,
    }
    design_path.parent.mkdir(parents=True, exist_ok=True)
    with design_path.open("w", encoding="utf-8") as f:
        json.dump(design, f, ensure_ascii=False, indent=2)


def _cc_slides_output_looks_like_capacity_issue(combined: str) -> bool:
    low = combined.lower()
    return "503" in combined or "service unavailable" in low or "high demand" in low


def _print_next_steps_503(design_path: Path) -> None:
    print()
    print(
        "【次の行動】503 エラーなど画像APIの一時障害の可能性があります。"
        "約5分後にもう一度スライド生成を実行してください: python3 generate.py"
    )
    print(f"（原稿 JSON は保存済み: {design_path}）")
    print()


def _print_next_steps_partial_png(
    design_path: Path, slides_dir: Path, expected: int, actual: int
) -> None:
    print()
    print(
        f"【次の行動】PNG が揃っていません（期待 {expected} 枚 / 実際 {actual} 枚）。"
        "約5〜15分後にもう一度 `python3 generate.py` を実行してください。"
    )
    print(
        f"1枚だけ直す例: python3 regenerate_slide.py --design {design_path} "
        f"--slide 1 --slides-dir {slides_dir}  （--slide は 1〜{expected}）"
    )
    print(f"（原稿 JSON: {design_path}）")
    print()


def run_cc_slides(design_path: Path, output_subdir: Path) -> str:
    """cc-slides の generate.js を subprocess で呼ぶ。戻り値は stdout+stderr 連結（診断用）。"""
    if not CC_ENGINE.exists():
        sys.exit(
            "❌ cc-slides エンジンが見つかりません。\n"
            f"   期待1（従来）: {ROOT.parent / 'cc-slides' / 'slides' / 'engine' / 'generate.js'}\n"
            f"   期待2（同梱）: {ROOT / 'vendor' / 'cc-slides' / 'slides' / 'engine' / 'generate.js'}\n"
            "   いずれかに配置し、`slides/engine` で `npm install` 済みか確認してください。"
        )

    print(f"🎨 cc-slides 呼び出し中（design: {design_path.name}）...")
    cmd = [
        "node", str(CC_ENGINE),
        "--design", str(design_path),
        "--out", str(output_subdir),
    ]
    # cc-slides は projectRoot から .env を読む。cwd を CC_SLIDES に
    result = subprocess.run(cmd, cwd=str(CC_SLIDES), capture_output=True, text=True)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    combined = (result.stdout or "") + (result.stderr or "")

    if result.returncode != 0:
        if _cc_slides_output_looks_like_capacity_issue(combined):
            _print_next_steps_503(design_path)
        else:
            print()
            print(
                "【次の行動】cc-slides が失敗しました。ログを確認し、数分後に "
                "`python3 generate.py` を再実行してください。"
            )
            print(f"（原稿 JSON: {design_path}）")
            print()
        sys.exit(f"❌ cc-slides の実行に失敗しました（exit code: {result.returncode}）")

    if _cc_slides_output_looks_like_capacity_issue(combined):
        _print_next_steps_503(design_path)

    return combined


def verify_output(output_subdir: Path, expected_count: int, design_path: Path) -> None:
    """OUTPUT-SPEC.md「検証ルール（生成後）」"""
    slides_dir = output_subdir / "slides"
    if not slides_dir.exists():
        print()
        print("【次の行動】slides フォルダがありません。数分後に `python3 generate.py` を再実行してください。")
        print(f"（原稿 JSON: {design_path}）")
        print()
        sys.exit(f"❌ 出力ディレクトリが存在しません: {slides_dir}")
    pngs = sorted(slides_dir.glob("slide-*.png"))
    if len(pngs) != expected_count:
        print(f"⚠️  期待={expected_count} 実際={len(pngs)} 枚（一部失敗の可能性）")
        _print_next_steps_partial_png(design_path, slides_dir, expected_count, len(pngs))
    for p in pngs:
        if p.stat().st_size == 0:
            print()
            print(
                "【次の行動】空の PNG があります。`python3 regenerate_slide.py` で該当枚を再生成するか、"
                "数分後に `python3 generate.py` を再実行してください。"
            )
            print(f"（原稿 JSON: {design_path}）")
            print()
            sys.exit(f"❌ 空のPNG: {p}")
    print(f"✅ 出力確認: {len(pngs)} 枚のPNG")


def main():
    parser = argparse.ArgumentParser(description="販売スライド画像自動生成")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="入力YAML（既定: product.yaml）")
    parser.add_argument("--dry-run", action="store_true", help="image-design.jsonの生成までで停止（cc-slidesを呼ばない）")
    parser.add_argument(
        "--engine",
        choices=sorted(ENGINE_FILES.keys()),
        default=DEFAULT_ENGINE,
        help=f"画像生成エンジン（既定: {DEFAULT_ENGINE}）。gemini25=安定版 / gemini3=プレビュー（503頻発）",
    )
    args = parser.parse_args()

    # --engine でcc-slidesエンジンを再解決
    global CC_SLIDES, CC_ENGINE
    CC_SLIDES, CC_ENGINE = _resolve_cc_slides(ENGINE_FILES[args.engine])
    print(f"⚙️  画像生成エンジン: {args.engine} ({ENGINE_FILES[args.engine]})")

    load_dotenv(ROOT / ".env", override=True)
    if not os.getenv("ANTHROPIC_API_KEY"):
        sys.exit("❌ ANTHROPIC_API_KEY が設定されていません。.env を確認してください")

    product = load_product(args.input)
    meta = product.get("meta") or {}
    sales_mode = resolve_sales_mode(meta)
    style = meta.get("style", DEFAULT_STYLE)
    preset = meta.get("preset", DEFAULT_PRESET)

    if style not in ALLOWED_STYLES:
        sys.exit(f"❌ 不正な style: {style}。許可値: {sorted(ALLOWED_STYLES)}")
    if preset not in ALLOWED_PRESETS:
        sys.exit(f"❌ 不正な preset: {preset}。許可値: {sorted(ALLOWED_PRESETS)}")

    print(f"📄 入力: {args.input.name}")
    print(f"🎨 style: {style} / preset: {preset} / sales_mode: {sales_mode}")

    product_yaml_text = args.input.read_text(encoding="utf-8")

    # ─── Step 1: 訴求軸の検出（手動オーバーライドがあればスキップ） ───
    positioning_override = (meta.get("positioning") or {})
    if positioning_override.get("primary_angle"):
        primary = positioning_override["primary_angle"]
        secondary = positioning_override.get("secondary_angle")
        if primary not in ALLOWED_ANGLES:
            sys.exit(f"❌ meta.positioning.primary_angle={primary} は許可値外。許可値: {sorted(ALLOWED_ANGLES)}")
        if secondary is not None and secondary not in ALLOWED_ANGLES:
            sys.exit(f"❌ meta.positioning.secondary_angle={secondary} は許可値外")
        detected = {
            "primary_angle": primary,
            "secondary_angle": secondary,
            "reasoning": "手動オーバーライド（meta.positioning で指定）",
        }
        print(f"🎯 訴求軸（手動指定）: {primary}（secondary: {secondary}）")
    else:
        detected = detect_positioning(product_yaml_text)
        print(f"🎯 訴求軸（自動検出）: {detected['primary_angle']}（secondary: {detected.get('secondary_angle')}）")
        print(f"   理由: {detected.get('reasoning', '')}")

    # ─── Step 2: スライド原稿生成 ───
    prompt = build_slides_prompt(product_yaml_text, detected, sales_mode)
    result = call_claude(prompt, label="slides generation")
    images = result.get("images", [])
    validate_images(images, sales_mode)

    base_name = meta.get("output_name") or product.get("product", {}).get("name", "pitch")
    # 同一日内の再実行で上書きしないよう、日付に加えて時分秒を付与する
    run_stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_subdir = OUTPUT_DIR / f"{safe_name(base_name)}_{run_stamp}"
    output_subdir.mkdir(parents=True, exist_ok=True)

    # 訴求検出結果を保存（透明性・再現性のため）
    positioning_path = output_subdir / "detected_positioning.json"
    with positioning_path.open("w", encoding="utf-8") as f:
        json.dump(detected, f, ensure_ascii=False, indent=2)
    print(f"📝 detected_positioning.json: {positioning_path}")

    design_path = output_subdir / "image-design.json"
    write_design_json(images, style, preset, design_path)
    print(f"📝 image-design.json: {design_path}")

    if args.dry_run:
        print("🛑 --dry-run 指定のため、cc-slides は呼びません")
        return

    run_cc_slides(design_path, output_subdir)
    if args.engine == "manual":
        manual_md = output_subdir / "manual_procedure.md"
        print(f"📘 手動手順書: {manual_md}")
        print(f"💡 確認: open {manual_md}")
        print("💡 AI Studio で各プロンプトを実行し、生成PNGを slides/ に保存してください")
        return
    verify_output(output_subdir, len(images), design_path)
    print(f"🎉 出力完了: {output_subdir}/slides/")
    print("💡 確認: open " + str(output_subdir / "slides"))


if __name__ == "__main__":
    main()
