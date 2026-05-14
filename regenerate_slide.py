#!/usr/bin/env python3
"""
既存の image-design.json から、指定1枚だけ Gemini（cc-slides）で再生成する。
Claude は呼ばない（中間JSONの再現性を保つ）。

例:
  python3 regenerate_slide.py \\
    --design output/claude_code_7day_bootcamp_20260510_210924/image-design.json \\
    --slide 9 \\
    --slides-dir output/claude_code_7day_bootcamp_20260510_210924/slides
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# generate.py と同じ cc-slides 解決
ROOT = Path(__file__).parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def main() -> None:
    parser = argparse.ArgumentParser(description="image-design.json の1枚だけ PNG を再生成")
    parser.add_argument("--design", type=Path, required=True, help="image-design.json のパス")
    parser.add_argument(
        "--slide",
        type=int,
        required=True,
        help="1始まりのスライド番号（standard なら最大15、attack なら15）",
    )
    parser.add_argument(
        "--slides-dir",
        type=Path,
        required=True,
        help="slide-9.png を書き込む slides ディレクトリ",
    )
    args = parser.parse_args()

    import generate as gen

    if not gen.CC_ENGINE.is_file():
        sys.exit(
            "❌ cc-slides が見つかりません。\n"
            f"   {gen.CC_ENGINE}\n"
            "   ../cc-slides または vendor/cc-slides を配置してください。"
        )

    if not args.design.is_file():
        sys.exit(f"❌ design が見つかりません: {args.design}")

    design = json.loads(args.design.read_text(encoding="utf-8"))
    images = design.get("images") or []
    n = args.slide
    if n < 1 or n > len(images):
        sys.exit(f"❌ --slide {n} が範囲外です（1〜{len(images)}）")

    one = images[n - 1]
    mini = {
        "type": "series",
        "style_base": design.get("style_base", "stripe"),
        "preset": design.get("preset", "video-slide"),
        "images": [one],
    }
    if design.get("style_description"):
        mini["style_description"] = design["style_description"]

    args.slides_dir.mkdir(parents=True, exist_ok=True)
    out_png = args.slides_dir / f"slide-{n}.png"

    with tempfile.TemporaryDirectory(prefix="cc-pitch-slide-") as tmp:
        tmp_path = Path(tmp)
        mini_path = tmp_path / "mini-design.json"
        mini_path.write_text(json.dumps(mini, ensure_ascii=False, indent=2), encoding="utf-8")
        batch_out = tmp_path / "batch"
        cmd = [
            "node",
            str(gen.CC_ENGINE),
            "--design",
            str(mini_path),
            "--out",
            str(batch_out),
        ]
        print(f"🎨 スライド {n} のみ再生成（cc-slides）...")
        r = subprocess.run(cmd, cwd=str(gen.CC_SLIDES))
        if r.returncode != 0:
            sys.exit(f"❌ cc-slides 失敗（exit {r.returncode}）")

        generated = batch_out / "slides" / "slide-1.png"
        if not generated.is_file() or generated.stat().st_size == 0:
            sys.exit(f"❌ 生成PNGがありません: {generated}")

        shutil.copy2(generated, out_png)
        print(f"✅ 書き込み: {out_png}")


if __name__ == "__main__":
    main()
