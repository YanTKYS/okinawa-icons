#!/usr/bin/env python3
"""icons/ と color/ の SVG を埋め込んだ index.html を作る(標準ライブラリのみ)。

SVG を直したら `python3 tools/build_gallery.py` を実行する。
currentColor を効かせるため、<img> ではなくインライン SVG にしている。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS = [
    ("shisa", "シーサー", "赤瓦の屋根に座る屋根獅子。四角く開いた口と牙、丸い目、背後に立つ尾。"),
    ("sanshin", "三線", "糸巻きは正面から見て左1本・右2本。角の丸い胴に蛇皮の斑紋。"),
    ("hibiscus", "ハイビスカス", "花の外まで長く突き出すしべの柱。花びら5枚は少し巻いた形。"),
    ("hare-boat", "ハーレー舟", "龍頭のない低く長いサバニ。漕ぎ手と櫂の傾きをそろえ、舟尾に舵取り。"),
    ("mikagan", "ミーカガン", "左右別々の木枠。内側が尖り、中央を紐で結ぶ。"),
    ("itoman-outline", "糸満市の輪郭", "国土数値情報を簡略化した市域。離れた小島は省略。"),
]
COLOR = [("shisa", "シーサー（カラー）"), ("hibiscus", "ハイビスカス（カラー）")]
SIZES = (16, 24, 32, 64)


def svg(path, size, label=None):
    s = path.read_text(encoding="utf-8").strip()
    s = re.sub(r"\s*<title>.*?</title>|\s*<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r">\s+<", "><", s)
    a11y = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true"'
    return s.replace('width="24" height="24"', f'width="{size}" height="{size}" {a11y}', 1)


def panel(path, theme):
    cells = "".join(f'<li>{svg(path, z)}<span>{z}</span></li>' for z in SIZES)
    name = {"light": "明るい背景", "dark": "暗い背景"}[theme]
    return f'<ul class="sizes {theme}" aria-label="{name}">{cells}</ul>'


def row(folder, slug, name, note=""):
    p = ROOT / folder / f"{slug}.svg"
    return f'''<article>
<div class="big">{svg(p, 168, name)}</div>
<div class="body"><h3>{name}</h3><p><code>{folder}/{slug}.svg</code></p>{f"<p>{note}</p>" if note else ""}
<div class="panels">{panel(p, "light")}{panel(p, "dark")}</div></div>
</article>'''


def strip(theme, size):
    return (f'<div class="strip {theme}">' +
            "".join(svg(ROOT / "icons" / f"{s}.svg", size) for s, _, _ in ICONS) + "</div>")


uses = "".join(f'<li>{svg(ROOT / "icons" / f"{s}.svg", 24)}{n}</li>' for s, n, _ in ICONS)
small = "".join(f'<li>{svg(ROOT / "icons" / f"{s}.svg", 16)}{n}</li>' for s, n, _ in ICONS)

HTML = f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>沖縄・糸満アイコン試作（Claude Code案）</title>
<style>
:root{{--ink:#1b2a33;--paper:#fff;--line:#d5dce0;--sub:#566570;--ground:#f4f6f7}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--ground);color:#1b2a33;font:16px/1.7 system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic UI",Meiryo,sans-serif}}
main{{max-width:1060px;margin:0 auto;padding:32px 20px 64px}}
h1{{font-size:26px;line-height:1.4;margin:0 0 4px}}
h2{{font-size:19px;margin:44px 0 12px}}
h3{{font-size:17px;margin:0}}
p{{margin:0}} code{{font-size:13px;color:var(--sub)}}
ul{{list-style:none;margin:0;padding:0}}
svg{{display:block;flex:none}}
.ctl{{display:flex;flex-wrap:wrap;gap:8px 24px;margin-top:16px}}
.ctl label{{display:flex;align-items:center;gap:8px}}
.strip{{display:flex;flex-wrap:wrap;gap:20px 28px;padding:20px 24px;border:1px solid var(--line)}}
.light{{background:#fff;color:var(--ink)}}
.dark{{background:#14212a;color:var(--ink-dark,#f2f5f6)}}
article{{display:flex;gap:24px;padding:20px 0;border-top:1px solid var(--line)}}
.big{{flex:none;width:168px;height:168px;background:#fff;color:var(--ink)}}
.grid .big{{background-image:linear-gradient(#cfe0e8 1px,transparent 1px),linear-gradient(90deg,#cfe0e8 1px,transparent 1px);background-size:7px 7px}}
.body{{flex:1;min-width:0}}
.panels{{display:flex;flex-wrap:wrap;gap:12px;margin-top:12px}}
.sizes{{display:flex;align-items:flex-end;gap:22px;padding:14px 20px 8px;border:1px solid var(--line)}}
.sizes li{{display:flex;flex-direction:column;align-items:center;gap:6px;font-size:12px}}
.sizes span{{opacity:.8}}
.use{{display:flex;flex-wrap:wrap;gap:10px 24px;padding:16px 20px;border:1px solid var(--line)}}
.use li{{display:flex;align-items:center;gap:8px}}
.use.s{{font-size:13px}} .use.s li{{gap:5px}}
.use+.use,.strip+.strip{{border-top:0}}
footer{{margin-top:44px;padding-top:16px;border-top:1px solid var(--line);font-size:13px;color:var(--sub)}}
@media(max-width:620px){{article{{flex-direction:column}}.sizes{{gap:16px;padding-inline:14px}}}}
</style>
</head>
<body>
<main>
<h1>沖縄・糸満アイコン試作（Claude Code案）</h1>
<p>比較検討用の試作です。正式版ではありません。数字は表示サイズ（px）。</p>
<div class="ctl">
<label>明るい背景の線の色 <input type="color" id="c1" value="#1b2a33"></label>
<label>暗い背景の線の色 <input type="color" id="c2" value="#f2f5f6"></label>
<label><input type="checkbox" id="g"> 大きい表示に24×24の方眼を重ねる</label>
</div>

<h2>並べたとき</h2>
{strip("light", 48)}{strip("dark", 48)}

<h2>単色・線画</h2>
{"".join(row("icons", *i) for i in ICONS)}

<h2>カラー（参考）</h2>
{"".join(row("color", *i) for i in COLOR)}

<h2>文字と並べたとき</h2>
<ul class="use light">{uses}</ul>
<ul class="use s light">{small}</ul>
<ul class="use dark">{uses}</ul>

<footer>糸満市の輪郭：「国土数値情報（行政区域データ）」（国土交通省、2025年1月1日時点、CC BY 4.0、<a href="https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2025.html">配布ページ</a>）を加工して作成。簡略化しているため、境界の確認や測量には使えません。</footer>
</main>
<script>
const r=document.documentElement.style,$=i=>document.getElementById(i);
$("c1").oninput=e=>r.setProperty("--ink",e.target.value);
$("c2").oninput=e=>r.setProperty("--ink-dark",e.target.value);
$("g").onchange=e=>document.body.classList.toggle("grid",e.target.checked);
</script>
</body>
</html>
'''
(ROOT / "index.html").write_text(HTML, encoding="utf-8")
print("index.html を更新しました")
