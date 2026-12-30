#!/usr/bin/env python3
"""icons/ の SVG と metadata.json を検査する(標準ライブラリのみ)。

  python3 tools/validate.py                       通常の検査
  python3 tools/validate.py --compare-prototypes  試作と同一かも確認

余白・はみ出し・見え方は対象外。docs/design-guidelines.md の手順で目視確認する。
"""
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "icons"
SVG = "{http://www.w3.org/2000/svg}"
ALLOWED = {"svg", "title", "desc", "g", "path", "circle", "ellipse", "rect", "line", "polyline", "polygon"}
# 参照や見た目の外部依存につながる属性は許可しない
ATTRS = set("""xmlns width height viewBox fill stroke stroke-width stroke-linecap stroke-linejoin fill-rule
 transform d cx cy r rx ry x y x1 y1 x2 y2 points opacity""".split())
errors = []


def check(ok, msg):
    if not ok:
        errors.append(msg)
    return ok


def check_svg(path, style, spec, title, palette):
    rel = path.relative_to(ROOT)
    text = path.read_text(encoding="utf-8")
    check("<!DOCTYPE" not in text and "<!ENTITY" not in text and "<?xml-stylesheet" not in text,
          f"{rel}: DOCTYPE・実体・スタイル参照は使えない")
    try:
        root = ET.fromstring(text)
    except ET.ParseError as e:
        return check(False, f"{rel}: XML として不正 ({e})")
    size = spec["viewBox"].split()[2]
    check(root.tag == SVG + "svg", f"{rel}: ルートが svg ではない")
    check(root.get("viewBox") == spec["viewBox"], f"{rel}: viewBox が {spec['viewBox']} ではない")
    check(root.get("width") == root.get("height") == size, f"{rel}: width/height が {size} ではない")
    check(root.findtext(SVG + "title") == title, f"{rel}: title が日本語名「{title}」と一致しない")
    paints = set()
    for el in root.iter():
        tag = el.tag.replace(SVG, "") if isinstance(el.tag, str) else str(el.tag)
        check(tag in ALLOWED, f"{rel}: 使えない要素 <{tag}>")
        for k, v in el.attrib.items():
            check(k in ATTRS, f"{rel}: 使えない属性 {k}")
            check("url(" not in v and "var(" not in v, f"{rel}: 参照を含む値 {k}={v}")
            if k in ("fill", "stroke"):
                paints.add(v)
    paints.discard("none")
    if style == "color":
        norm = {"#" + "".join(c * 2 for c in p[1:]) if re.fullmatch(r"#[0-9a-fA-F]{3}", p) else p for p in paints}
        extra = {p.upper() for p in norm} - palette
        check(not extra, f"{rel}: パレットにない色 {sorted(extra)}")
        check(root.get("fill") is not None, f"{rel}: ルートに fill の指定がない")
    else:
        check(paints == {"currentColor"}, f"{rel}: currentColor 以外の色 {sorted(paints - {'currentColor'})}")
    if style == "outline":
        check(root.get("stroke-width") is not None, f"{rel}: ルートに stroke-width がない")


def check_readme(icons, cats):
    """README.md の件数・分野別の一覧・全題材の表が、収録内容と食い違わないようにする"""
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    lines = text.splitlines()
    want = (len(icons), sum(len(i["styles"]) for i in icons))
    shown = [(int(a), int(b)) for a, b in re.findall(r"(\d+)題材・(\d+)点", text)]
    check(shown and set(shown) == {want}, f"README.md: 件数が「{want[0]}題材・{want[1]}点」ではない")
    for cat, label in cats.items():
        row = "".join(x for x in lines if x.startswith(f"| {label} |"))
        have = re.findall(r'href="icons/[a-z]+/([^"/]+)\.svg"', row)
        need = [i["slug"] for i in icons if i["category"] == cat]
        check(sorted(have) == sorted(need), f"README.md: 分野「{label}」の一覧が収録内容と異なる {sorted(set(have) ^ set(need))}")
    for icon in icons:
        slug = icon["slug"]
        row = "".join(x for x in lines if x.startswith(f"| {icon['name']['ja']} | `{slug}` |"))
        have = re.findall(r"\]\((icons/[^)]+)\)", row)
        check(sorted(have) == sorted(f"icons/{s}/{slug}.svg" for s in icon["styles"]),
              f"README.md: 全題材の表に {slug} の行がないか、SVGへのリンクが収録内容と異なる")


def main():
    meta = json.loads((ICONS / "metadata.json").read_text(encoding="utf-8"))
    styles, cats = meta["styles"], meta["categories"]
    palette = {p["hex"].upper() for p in meta["palette"]}
    check(len(palette) == len(meta["palette"]), "metadata: パレットの色が重複")
    guide = (ROOT / "docs/design-guidelines.md").read_text(encoding="utf-8").upper()
    for c in sorted(palette):
        check(c in guide, f"docs/design-guidelines.md: パレットの色 {c} の記載がない")

    expected, seen = set(), set()
    for icon in meta["icons"]:
        slug = icon["slug"]
        check(re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug), f"{slug}: slug が kebab-case ではない")
        check(slug not in seen, f"{slug}: slug が重複")
        seen.add(slug)
        check(icon["name"].get("ja") and icon["name"].get("en"), f"{slug}: 日本語名か英語名がない")
        words = icon.get("keywords", [])
        check(isinstance(words, list) and all(isinstance(w, str) and w.strip() for w in words),
              f"{slug}: keywords は空でない文字列の配列にする")
        check(icon["category"] in cats, f"{slug}: 未定義のカテゴリ {icon['category']}")
        check(icon["references"], f"{slug}: references がない")
        check(set(icon["styles"]) <= set(styles), f"{slug}: 未定義のスタイル")
        if icon["status"] == "held":
            check(not icon["styles"], f"{slug}: 保留中なのに styles がある")
            check(icon.get("heldReason"), f"{slug}: heldReason がない")
            for p in icon.get("candidates", {}).values():
                check((ROOT / p).is_file(), f"{slug}: 候補 {p} がない")
            continue
        if not check(icon["status"] == "included", f"{slug}: status は included か held"):
            continue
        check(icon["styles"], f"{slug}: styles が空")
        for st in icon["styles"]:
            path = ICONS / st / f"{slug}.svg"
            expected.add(path)
            if check(path.is_file(), f"{slug}: {st} の SVG がない"):
                check_svg(path, st, styles[st], icon["name"]["ja"], palette)
                if "attribution" in icon:
                    svg = path.read_text(encoding="utf-8")
                    for key in ("sourceUrl", "licenseUrl"):
                        check(icon["attribution"][key] in svg, f"{path.relative_to(ROOT)}: SVG 内に {key} がない")
                if "--compare-prototypes" in sys.argv:
                    src = ROOT / icon["derivedFrom"][st]
                    check(src.read_bytes() == path.read_bytes(), f"{path.relative_to(ROOT)}: 試作と内容が異なる")

    for p in sorted(ICONS.rglob("*")):
        if p.is_file() and p.name != "metadata.json":
            check(p in expected, f"{p.relative_to(ROOT)}: metadata.json の収録対象にない")

    check_readme([i for i in meta["icons"] if i["status"] == "included"], cats)

    # ギャラリーに載せたライセンス全文が、LICENSES/ と食い違わないようにする
    page = (ROOT / "gallery/license.html").read_text(encoding="utf-8")
    for name in ("CC0-1.0", "MIT"):
        shown = re.search(rf'<pre id="{re.escape(name)}">(.*?)</pre>', page, re.S)
        full = (ROOT / "LICENSES" / f"{name}.txt").read_text(encoding="utf-8")
        check(shown and html.unescape(shown[1]) == full, f"gallery/license.html: {name} の全文が LICENSES/ と一致しない")

    for md in [ROOT / "README.md", ROOT / "AGENTS.md", ROOT / "LICENSE.md", *sorted((ROOT / "docs").glob("*.md"))]:
        for link in re.findall(r"\]\(([^)#\s]+)[^)]*\)", md.read_text(encoding="utf-8")):
            if not re.match(r"[a-z]+:", link):
                check((md.parent / link).exists(), f"{md.relative_to(ROOT)}: リンク切れ {link}")

    if errors:
        print("\n".join(errors))
        sys.exit(f"NG: {len(errors)} 件")
    held = sum(i["status"] == "held" for i in meta["icons"])
    print(f"OK: 収録 {len(seen) - held} 題材・SVG {len(expected)} 点、保留 {held} 題材")


if __name__ == "__main__":
    main()
