#!/usr/bin/env python3
"""公開用の静的サイトと、配布する SVG の一覧を新しいディレクトリに作る。"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GALLERY = ROOT / "gallery"
SITE_FILES = ("index.html", "license.html", "favicon.svg", "style.css", "app.js")


def read_source(path):
    if path.resolve() != path:
        sys.exit(f"シンボリックリンクは対象外です: {path}")
    return path.read_bytes()


def stage_data(meta):
    # build_gallery.py --check で照合済みのデータから、開発用の保留名だけを除く。
    source = read_source(GALLERY / "data.js").decode("utf-8")
    header, marker, body = source.partition("window.ICON_DATA = ")
    if not marker or not body.rstrip().endswith(";"):
        sys.exit("gallery/data.js の形式を確認してください")
    data = json.loads(body.rstrip()[:-1])
    data["held"] = []

    included = [icon for icon in meta["icons"] if icon["status"] == "included"]
    if [icon["slug"] for icon in included] != [item["slug"] for item in data["icons"]]:
        sys.exit("収録題材とギャラリーが一致しません")
    files = []
    credits = {}
    for icon, item in zip(included, data["icons"]):
        slug = icon["slug"]
        if sorted(icon["styles"]) != sorted(item["svg"]):
            sys.exit(f"{slug}: スタイルが一致しません")
        if "attribution" in icon:
            credits[slug] = icon["attribution"]
        for style in icon["styles"]:
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", style):
                sys.exit(f"不正なスタイル名: {style}")
            path = Path("icons", style, f"{slug}.svg")
            svg = read_source(ROOT / path).decode("utf-8").replace("\r\n", "\n")
            if svg != item["svg"][style]:
                sys.exit(f"{path}: SVG の原文が一致しません")
            files.append(path.as_posix())

    payload = json.dumps(data, ensure_ascii=False, indent=1)
    payload = payload.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    manifest = {"license": meta["license"], "files": files, "attribution": credits}
    return (header + marker + payload + ";\n").encode("utf-8"), manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="未作成の出力先（親ディレクトリは既存）")
    out = parser.parse_args().output

    # --check は先に validate.py を実行する。失敗時は出力先を作らない。
    check = [sys.executable, str(ROOT / "tools/build_gallery.py"), "--check"]
    if subprocess.run(check).returncode:
        sys.exit("検査に失敗しました")
    meta = json.loads(read_source(ROOT / "icons/metadata.json"))
    site = {name: read_source(GALLERY / name) for name in SITE_FILES}
    site["data.js"], manifest = stage_data(meta)

    # 空のディレクトリやリンクも含め、既存の出力先は再利用しない。
    out.mkdir()
    (out / "site").mkdir()
    for name, content in site.items():
        (out / "site" / name).write_bytes(content)
    listing = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    (out / "manifest.json").write_bytes(listing.encode("utf-8"))
    print(f"公開用サイト: {out / 'site/index.html'}")
    print(f"配布一覧: {out / 'manifest.json'}（SVG {len(manifest['files'])} 点）")
    print(meta["license"]["note"])


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
