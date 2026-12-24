#!/usr/bin/env python3
"""ステージング結果から、収録 SVG の配布 ZIP とリリース本文を作る(標準ライブラリのみ)。

  python3 tools/stage_release.py ../okinawa-release
  python3 tools/package_release.py v0.1.0 ../okinawa-release

出力先(ステージング先)に次を作り、ZIP を読み直して原本と照合する。
  okinawa-icons-v0.1.0-svg.zip / release-notes.md
同じコミットと版からは、常に同じ ZIP になる。
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://yantkys.github.io/okinawa-icons/"
LICENSES = ("LICENSE.md", "LICENSES/CC0-1.0.txt", "LICENSES/MIT.txt")


def included_files(meta):
    return [f"icons/{s}/{i['slug']}.svg" for i in meta["icons"] if i["status"] == "included" for s in i["styles"]]


def credits_text(credits):
    if not credits:
        return "このZIPに、出典の表示が必要な素材は含まれていません。\n"
    lines = ["次の素材はCC0の対象ではありません。使うときは、出典とライセンスを表示してください。\n\n"]
    lines += [f"- `{slug}`：{a['text']}　ライセンス：[{a['license']}]({a['licenseUrl']})\n" for slug, a in credits.items()]
    return "".join(lines)


def except_credits(credits):
    return "（下にある、出典の表示が必要な素材を除く）" if credits else ""


def readme(version, topics, count, credits):
    return f"""# 沖縄・糸満アイコン {version}（SVG素材集）

沖縄・糸満を題材にした、非公式のアイコン素材です。{topics}題材・{count}点のSVGが入っています。自治体や団体の公認を受けたものではありません。

## 使い方

| フォルダ | 特徴 | 推奨サイズ |
|---|---|---|
| `icons/outline/` | 線で描いた単色。細部を見せたいとき | 24px以上 |
| `icons/solid/` | 面で描いた単色。文字に添えるとき | 16px以上 |
| `icons/color/` | 配色つき。広報物や見出しの装飾に | 48px以上 |

- 資料には、SVGファイルを画像として挿入します。OutlineとSolidは黒で表示されます。
- PNGや、色を変えたSVGは、[ギャラリー]({SITE})で作れます。
- 形だけでは伝わりにくい題材には、名称を添えてください。
- 題材の名称、参考資料、未確認事項は [icons/metadata.json](icons/metadata.json) にあります。

## 利用条件

アイコンは **CC0 1.0** です{except_credits(credits)}。作者の表示なしに、改変や商用も含めて使えます。このZIPの文書とメタデータはMITです。範囲と例外は [LICENSE.md](LICENSE.md) を見てください（`LICENSE.md` はリポジトリ全体の説明で、このZIPにないフォルダにも触れています）。

## 出典の表示

{credits_text(credits)}"""


def notes(version, topics, count, credits, name, digest):
    return f"""沖縄・糸満を題材にした、非公式のアイコン素材です。{topics}題材・{count}点のSVGを収録しています。

**素材集は `{name}` です。** 「Source code」は開発用のファイル一式で、試作品なども含むため、素材集ではありません。

- 検索、PNGでの取得、色の変更：[ギャラリー]({SITE})
- アイコンは CC0 1.0 で、作者の表示なしに使えます{except_credits(credits)}。文書とメタデータはMITです。ZIP内の `LICENSE.md` に範囲と例外があります。
- 自治体や団体の公認を受けたものではありません。文化的な題材の未確認事項は、ZIP内の `icons/metadata.json` にあります。

{credits_text(credits)}
SHA-256（`{name}`）：`{digest}`
"""


def check_zip(path, top, expected, svgs, held):
    """書いた ZIP を読み直し、中身・原本との一致・文書のリンクを確かめる"""
    errors = []
    with zipfile.ZipFile(path) as z:
        if z.testzip():
            errors.append("ZIP が壊れている")
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != {f"{top}/{n}" for n in expected}:
            errors.append("収録ファイルが予定と一致しない")
        for f in (*svgs, *LICENSES):
            if z.read(f"{top}/{f}") != (ROOT / f).read_bytes():
                errors.append(f"{f}: 原本と一致しない")
        for f in names:
            if Path(f).stem in held:
                errors.append(f"{f}: 保留中の題材が入っている")
            if f.endswith(".md"):
                for link in re.findall(r"\]\(([^)#\s]+)", z.read(f).decode("utf-8")):
                    if not re.match(r"[a-z]+:", link) and f"{top}/{link}" not in names:
                        errors.append(f"{f}: リンク切れ {link}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("version", help="版。例: v0.1.0")
    parser.add_argument("stage", type=Path, help="stage_release.py の出力先")
    args = parser.parse_args()
    if not re.fullmatch(r"v(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)", args.version):
        sys.exit(f"版は v0.1.0 の形で指定してください: {args.version}")

    meta = json.loads((ROOT / "icons/metadata.json").read_text(encoding="utf-8"))
    manifest = json.loads((args.stage / "manifest.json").read_text(encoding="utf-8"))
    svgs, credits = manifest["files"], manifest["attribution"]
    if svgs != included_files(meta):
        sys.exit("manifest.json が収録内容と一致しません。ステージングからやり直してください")

    # 配布用のメタデータ: 保留中の題材と、試作品への参照を除く
    icons = [{k: v for k, v in i.items() if k != "derivedFrom"} for i in meta["icons"] if i["status"] == "included"]
    public = json.dumps({**meta, "icons": icons}, ensure_ascii=False, indent=2) + "\n"
    if "prototypes/" in public:
        sys.exit("配布用のメタデータに試作品への参照が残っています")

    topics, count = len(icons), len(svgs)
    content = {"README.md": readme(args.version, topics, count, credits).encode("utf-8")}
    content.update({f: (ROOT / f).read_bytes() for f in LICENSES})
    content["icons/metadata.json"] = public.encode("utf-8")
    content.update({f: (ROOT / f).read_bytes() for f in svgs})

    # 日時をコミットの日時に固定し、同じコミットからは同じ ZIP にする
    stamp = int(subprocess.run(["git", "log", "-1", "--format=%ct"], cwd=ROOT, capture_output=True, text=True, check=True).stdout)
    top = f"okinawa-icons-{args.version}"
    path = args.stage / f"{top}-svg.zip"
    with zipfile.ZipFile(path, "x") as z:  # 既存のファイルは上書きしない
        for name, data in content.items():
            info = zipfile.ZipInfo(f"{top}/{name}", time.gmtime(stamp)[:6])
            info.create_system, info.external_attr = 3, 0o100644 << 16
            z.writestr(info, data, zipfile.ZIP_DEFLATED, 9)

    held = {i["slug"] for i in meta["icons"] if i["status"] != "included"}
    errors = check_zip(path, top, content, svgs, held)
    if errors:
        path.unlink()
        sys.exit("\n".join(errors))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    (args.stage / "release-notes.md").write_text(notes(args.version, topics, count, credits, path.name, digest), encoding="utf-8")
    print(f"{path}（{topics}題材・SVG {count}点、原本と一致）\nSHA-256 {digest}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        sys.exit(f"ZIP を作れませんでした: {error}")
