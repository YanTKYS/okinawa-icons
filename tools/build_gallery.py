#!/usr/bin/env python3
"""icons/ から gallery/data.js を生成する(標準ライブラリのみ)。

  python3 tools/build_gallery.py          生成する
  python3 tools/build_gallery.py --check  最新かどうかだけを確かめる(書き込まない)

収録中(included)の題材だけを、SVG の原文のまま埋め込む。
保留中(held)の題材は、名前だけを渡し、SVG は渡さない。
同じ入力からは、常に同じ内容を出力する(日時などは入れない)。
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "gallery" / "data.js"


def build():
    meta = json.loads((ROOT / "icons/metadata.json").read_text(encoding="utf-8"))
    icons, held = [], []
    for icon in meta["icons"]:
        if icon["status"] != "included":
            held.append(icon["name"]["ja"])
            continue
        item = {k: icon[k] for k in ("slug", "name", "category", "references", "unverified")}
        if "keywords" in icon:
            item["keywords"] = icon["keywords"]
        if "attribution" in icon:
            item["attribution"] = icon["attribution"]
        # 改行は LF にそろえる(Windows で取得しても結果が変わらないように)
        item["svg"] = {s: (ROOT / "icons" / s / f"{icon['slug']}.svg").read_text(encoding="utf-8")
                       for s in meta["styles"] if s in icon["styles"]}
        icons.append(item)
    used = {i["category"] for i in icons}
    data = {
        "styles": {k: v["recommendedMinPx"] for k, v in meta["styles"].items()},
        "categories": {k: v for k, v in meta["categories"].items() if k in used},
        "icons": icons,
        "held": held,
    }
    body = json.dumps(data, ensure_ascii=False, indent=1)
    body = body.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return ("// tools/build_gallery.py が生成するファイル。直接編集しない。\n"
            "// svg の内容は CC0 1.0(attribution がある題材を除く)、そのほかは MIT。詳しくは license.html\n"
            f"window.ICON_DATA = {body};\n").encode("utf-8"), icons


def main():
    # 不正な SVG を埋め込まないよう、先に検査する
    if subprocess.run([sys.executable, str(ROOT / "tools/validate.py")]).returncode:
        sys.exit("検査に失敗したため、ギャラリーを生成しません")
    content, icons = build()
    summary = f"{len(icons)} 題材・SVG {sum(len(i['svg']) for i in icons)} 点"
    if "--check" in sys.argv[1:]:
        if not OUT.exists() or OUT.read_bytes().replace(b"\r\n", b"\n") != content:
            sys.exit("NG: gallery/data.js が古い。python3 tools/build_gallery.py を実行する")
        print(f"OK: gallery/data.js は最新({summary})")
        return
    OUT.write_bytes(content)
    print(f"gallery/data.js を生成({summary})")


if __name__ == "__main__":
    main()
