#!/usr/bin/env python3
"""index.html を作る(標準ライブラリのみ)。色や説明を変えたら実行する。

単体の SVG が画像として正しく出るかも確かめられるよう、<img> で各ファイルを参照する。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICONS = [
    ("shisa", "シーサー", "赤瓦と漆喰の屋根に座る屋根獅子。大きな口、丸い目、巻き毛。"),
    ("sanshin", "三線", "糸巻きは正面から見て左1本・右2本。胴は蛇皮の斑紋と胴巻き。"),
    ("hibiscus", "ハイビスカス", "赤い5枚の花びらと、花の外へ長く伸びるしべ。"),
    ("hare-boat", "ハーレー舟", "サバニ型の舟。前傾する漕ぎ手と、舟尾の舵取り。服の青は特定のムラを示さない。"),
    ("mikagan", "ミーカガン", "左右別々の木枠を紐でつなぎ、幅広の帯で頭に留める。"),
    ("itoman-outline", "糸満市の輪郭", "緑が市域。青い帯は海に面した側。"),
]
PALETTE = [
    ("赤瓦", "#C9552F", "外形"), ("アカバナー", "#DD3C41", "外形"), ("福木", "#3E8E4E", "外形"),
    ("海", "#17899B", "外形"), ("藍", "#3F6FA3", "外形"), ("木", "#B06E38", "外形"),
    ("明るい木・肌", "#C08050", "外形"), ("石", "#647383", "外形"), ("濃いうこん", "#C98A1B", "外形・細部"),
    ("濃い赤瓦", "#9E3B22", "影"), ("濃いアカバナー", "#B02A33", "影"), ("濃い木", "#7D4926", "影"),
    ("濃い福木", "#2C6B3A", "影"), ("うこん", "#F0B23A", "内側"), ("漆喰", "#FBF3E3", "内側"),
    ("ガラス", "#BFE0E6", "内側"), ("白", "#FFFFFF", "内側"), ("墨", "#24262B", "内側"),
]
DARK = "#14212A"
SIZES = (24, 48, 64, 96)


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
    return .2126 * c[0] + .7152 * c[1] + .0722 * c[2]


def ratio(a, b):
    a, b = sorted((lum(a), lum(b)), reverse=True)
    return (a + .05) / (b + .05)


used = {c.upper() for s, _, _ in ICONS
        for c in re.findall(r'="(#[0-9a-fA-F]{3,6})"', (ROOT / "icons" / f"{s}.svg").read_text(encoding="utf-8"))}
used = {"#" + "".join(x * 2 for x in c[1:]) if len(c) == 4 else c for c in used}
defined = {c.upper() for _, c, _ in PALETTE}
assert used == defined, f"パレットと使用色が不一致: {used ^ defined}"


def img(slug, size, alt="", base="icons"):
    return f'<img src="{base}/{slug}.svg" width="{size}" height="{size}" alt="{alt}">'


def sizes(slug, theme):
    label = "明るい背景" if theme == "light" else "暗い背景"
    return (f'<ul class="sizes {theme}" aria-label="{label}">' +
            "".join(f"<li>{img(slug, z)}<span>{z}</span></li>" for z in SIZES) + "</ul>")


rows = "".join(f'''<article><div class="big light">{img(s, 192, n)}</div>
<div class="body"><h3>{n}</h3><p>{d}</p><p><code>icons/{s}.svg</code></p>
<div class="panels">{sizes(s, "light")}{sizes(s, "dark")}</div></div></article>
''' for s, n, d in ICONS)
strip = "".join(img(s, 96, n) for s, n, _ in ICONS)
cards = "".join(f'<li>{img(s, 64)}<b>{n}</b></li>' for s, n, _ in ICONS)
styles = "".join(f'<tr><th scope="row">{n}</th><td>{img(s, 24, "", "../monochrome/outline")}{img(s, 64, "Outline", "../monochrome/outline")}</td>'
                 f'<td>{img(s, 24, "", "../monochrome/solid")}{img(s, 64, "Solid", "../monochrome/solid")}</td>'
                 f'<td>{img(s, 24)}{img(s, 64, "Color")}</td></tr>' for s, n, _ in ICONS)
pal = "".join(f'<tr><td><i style="background:{c}"></i></td><th scope="row">{n}</th><td><code>{c}</code></td><td>{u}</td>'
              f'<td>{ratio(c, "#FFFFFF"):.1f}</td><td>{ratio(c, DARK):.1f}</td></tr>' for n, c, u in PALETTE)

(ROOT / "index.html").write_text(f'''<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>沖縄・糸満 Colorアイコン試作</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#f4f6f7;color:#1b2a33;font:16px/1.7 system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic UI",Meiryo,sans-serif}}
main{{max-width:1120px;margin:0 auto;padding:32px 20px 64px}}
h1{{font-size:26px;line-height:1.4;margin:0 0 4px}} h2{{font-size:20px;margin:48px 0 12px}} h3{{font-size:18px;margin:0}}
p{{margin:0}} ul{{list-style:none;margin:0;padding:0}} code{{font-size:13px;color:#566570}} img{{display:block;flex:none}}
.light{{background:#fff}} .dark{{background:{DARK};color:#f2f5f6}}
.strip{{display:flex;flex-wrap:wrap;gap:20px 36px;padding:24px 28px}}
article{{display:flex;gap:28px;padding:22px 0;border-top:1px solid #d5dce0}}
.big{{flex:none;align-self:flex-start;padding:12px}} .body{{flex:1;min-width:0}}
.panels{{display:flex;flex-wrap:wrap;gap:12px;margin-top:12px}}
.sizes{{display:flex;align-items:flex-end;gap:18px;padding:16px 18px 8px}}
.sizes li{{display:flex;flex-direction:column;align-items:center;gap:6px;font-size:12px}}
.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}}
.cards li{{display:flex;flex-direction:column;align-items:center;gap:10px;padding:20px 8px;background:#fff}}
.notice{{display:flex;align-items:center;gap:20px;margin-top:12px;padding:20px 24px}} .notice b{{font-size:20px}}
.scroll{{overflow-x:auto;background:#fff}} table{{border-collapse:collapse;min-width:560px;width:100%}}
th,td{{padding:8px 14px;text-align:left;border-bottom:1px solid #e3e8eb;font-weight:400}} thead th{{font-weight:600}}
.st td img{{display:inline-block;vertical-align:middle;margin-right:16px}}
i{{display:block;width:44px;height:28px;border:1px solid #c5ced3}}
footer{{margin-top:48px;padding-top:16px;border-top:1px solid #d5dce0;font-size:13px;color:#566570;overflow-wrap:anywhere}}
@media(max-width:640px){{article{{flex-direction:column}}.sizes{{gap:12px;padding-inline:12px}}}}
</style>
</head>
<body><main>
<h1>沖縄・糸満 Colorアイコン試作</h1>
<p>48px以上での利用を想定した6題材です。24pxは参考表示。数字は表示サイズ（px）。</p>

<h2>並べたとき</h2>
<div class="strip light">{strip}</div><div class="strip dark">{strip}</div>

<h2>題材ごと</h2>
{rows}
<h2>使用例</h2>
<ul class="cards">{cards}</ul>
<div class="notice light">{img("hare-boat", 96)}<div><b>糸満ハーレーのお知らせ</b><p>見出しに添えた場合の例です（架空の文面）。</p></div></div>
<div class="notice dark">{img("mikagan", 96)}<div><b>ミーカガンづくり体験</b><p>暗い背景の見出しに添えた場合の例です（架空の文面）。</p></div></div>

<h2>3スタイルの比較</h2>
<p>OutlineとSolidは <code>prototypes/monochrome/</code> のファイルを参照しています。左が24px、右が64px。</p>
<div class="scroll"><table class="st"><thead><tr><th>題材</th><th>Outline</th><th>Solid</th><th>Color</th></tr></thead><tbody>{styles}</tbody></table></div>

<h2>パレット</h2>
<p>右の2列は、白と暗い背景（{DARK}）に対するコントラスト比です。</p>
<div class="scroll"><table><thead><tr><th>色</th><th>名前</th><th>値</th><th>使う場所</th><th>白</th><th>暗い背景</th></tr></thead><tbody>{pal}</tbody></table></div>

<footer>糸満市の輪郭：「国土数値情報（行政区域データ）」（国土交通省、2026年1月1日時点、<a href="https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2026.html">配布ページ</a>）を加工して作成。原データのライセンスは <a href="https://creativecommons.org/licenses/by/4.0/deed.ja">CC BY 4.0</a>。簡略化しているため、測量や境界の確認には使えません。</footer>
</main></body>
</html>
''', encoding="utf-8")
print("index.html を更新しました")
