#!/usr/bin/env python3
"""国土数値情報 N03(行政区域)から icons/itoman-outline.svg(カラー版)を作る。

  pip install shapely
  python3 build_itoman_outline.py N03-20260101_47.geojson ../icons/itoman-outline.svg [確認用の重ね図.svg]

陸は 1 色で塗る。海岸線か隣の市町との境界かは、隣接市町の面までの距離で判定し、
海岸線の側だけに海の帯を付ける。データにない区分や境界は加えない。
"""
import json
import math
import sys

import shapely
from shapely.geometry import LineString, Point, Polygon, shape
from shapely.ops import linemerge, unary_union

CODE = "47210"
SMOOTH_M = 90       # これより細い凹凸をならす半径
TOLERANCE_M = 95    # 簡略化の許容誤差
BORDER_M = 260      # 隣接市町からこの距離以内の線を「陸の境界」とみなす
BOX, LIVE = 48.0, 43.0
LAND, SEA, FOAM, BAND = "#3E8E4E", "#17899B", "#FBF3E3", 2.9


def main(src, dst, check=None):
    with open(src, encoding="utf-8") as f:
        feats = json.load(f)["features"]
    own, rest = [], []
    for x in feats:
        (own if x["properties"].get("N03_007") == CODE else rest).append(shape(x["geometry"]))
    area = unary_union(own)
    parts = list(getattr(area, "geoms", [area]))
    main_deg = max(parts, key=lambda p: p.area)
    others = unary_union([g for g in rest if g.distance(main_deg) < 0.02])

    # 市域中心を基準とする局所正距円筒図法(GRS80)
    lon0, lat0 = main_deg.centroid.coords[0]
    a, e2 = 6378137.0, 0.00669438002290
    s = math.sin(math.radians(lat0))
    n = a / math.sqrt(1 - e2 * s * s)
    m = a * (1 - e2) / (1 - e2 * s * s) ** 1.5
    kx = math.radians(1) * n * math.cos(math.radians(lat0))
    ky = math.radians(1) * m
    to_m = lambda c: (c - (lon0, lat0)) * (kx, ky)

    raw = Polygon(shapely.transform(main_deg, to_m).exterior)
    near = shapely.transform(others, to_m)
    r = SMOOTH_M
    smooth = raw.buffer(-r).buffer(2 * r).buffer(-r)
    smooth = max(getattr(smooth, "geoms", [smooth]), key=lambda p: p.area)
    simple = Polygon(smooth.exterior).simplify(TOLERANCE_M)

    coast = simple.exterior.difference(near.buffer(BORDER_M))
    if coast.geom_type != "LineString":
        coast = linemerge(coast)
    lines = sorted(getattr(coast, "geoms", [coast]), key=lambda g: -g.length)
    print("海岸線の候補(m):", [round(g.length) for g in lines])
    sea = lines[0]

    # 海の帯まで含めた外形を LIVE に収め、中央に置く
    k = LIVE / max(simple.bounds[2] - simple.bounds[0], simple.bounds[3] - simple.bounds[1])
    for _ in range(20):
        x0, y0, x1, y1 = unary_union([simple, sea.buffer(BAND / k, cap_style="flat")]).bounds
        k = LIVE / max(x1 - x0, y1 - y0)
    ox, oy = (BOX - (x1 - x0) * k) / 2, (BOX - (y1 - y0) * k) / 2
    q = lambda c: f"{round(ox + (c[0] - x0) * k, 2):g} {round(oy + (y1 - c[1]) * k, 2):g}"

    land_d = "M" + "L".join(q(c) for c in simple.exterior.coords[:-1]) + "Z"
    sea_d = "M" + "L".join(q(c) for c in sea.coords)
    with open(dst, "w", encoding="utf-8") as f:
        f.write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="48" height="48" viewBox="0 0 48 48" fill="none">
  <title>糸満市の輪郭</title>
  <desc>「国土数値情報（行政区域データ）」（国土交通省、2026年1月1日時点、https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2026.html ）を加工して作成。原データのライセンス: CC BY 4.0（https://creativecommons.org/licenses/by/4.0/deed.ja ）。加工内容: 糸満市の最大の面を抽出し、簡略化・縮小・着色。青い帯は海に面した側を示す。白い線は白黒印刷で陸と海を見分けるための区切り。測量や境界の確認には使えません。</desc>
  <path d="{sea_d}" stroke="{SEA}" stroke-width="{2*BAND:g}" stroke-linejoin="round"/>
  <path d="{sea_d}" stroke="{FOAM}" stroke-width="1.6" stroke-linejoin="round"/>
  <path d="{land_d}" fill="{LAND}"/>
</svg>
''')
    ds = sorted(raw.exterior.distance(Point(c)) for c in simple.exterior.segmentize(20).coords)
    print(f"面の数 {len(parts)} / 頂点 {len(raw.exterior.coords)-1} -> {len(simple.exterior.coords)-1}")
    print(f"1 ユニット = {1/k:.0f} m / 面積比 {simple.area/raw.area:.3f} / 線のずれ 中央値 {ds[len(ds)//2]:.0f} m・最大 {ds[-1]:.0f} m")
    if check:
        ring = lambda g: "M" + "L".join(q(c) for c in g.coords)
        nb = "".join(ring(p.exterior) for p in getattr(near, "geoms", [near]))
        with open(check, "w", encoding="utf-8") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="900" height="900" fill="none">'
                    f'<path d="{nb}" fill="#f3d9a8"/><path d="{ring(raw.exterior)}" fill="#bbb"/>'
                    f'<path d="{ring(simple.exterior)}" stroke="#d00" stroke-width=".2"/>'
                    f'<path d="{ring(sea)}" stroke="#06c" stroke-width=".35"/></svg>')


if __name__ == "__main__":
    main(*sys.argv[1:4])
