#!/usr/bin/env python3
"""国土数値情報 N03(行政区域)の GeoJSON から itoman-outline.svg を生成する。

使い方:
  pip install shapely
  python3 build_itoman_outline.py N03-20250101_47.geojson ../icons/itoman-outline.svg

処理: 糸満市(47210)を抽出 → 局所平面(m)へ投影 → 最大面のみ採用 →
      閉・開処理で細い水路と突起を整理 → Douglas-Peucker で簡略化 → 24x24 に配置。
"""
import json
import math
import sys

import shapely
from shapely.geometry import Point, Polygon, shape
from shapely.ops import unary_union

CODE = "47210"
SMOOTH_M = 220      # 24px で 1 線幅(約 790m)より細い凹凸をならす半径
TOLERANCE_M = 230   # 簡略化の許容誤差
BOX = 24.0
LIVE = 18.5         # 線の中心が収まる長辺(線幅 1.5 を足して 20)


def main(src, dst):
    with open(src, encoding="utf-8") as f:
        feats = json.load(f)["features"]
    area = unary_union([shape(x["geometry"]) for x in feats
                        if x["properties"].get("N03_007") == CODE])
    parts = list(getattr(area, "geoms", [area]))
    main_deg = max(parts, key=lambda p: p.area)

    # 市域中心を基準とする局所正距円筒図法。GRS80 の曲率半径を使用。
    lon0, lat0 = main_deg.centroid.coords[0]
    a, e2 = 6378137.0, 0.00669438002290
    s = math.sin(math.radians(lat0))
    n = a / math.sqrt(1 - e2 * s * s)
    m = a * (1 - e2) / (1 - e2 * s * s) ** 1.5
    kx = math.radians(1) * n * math.cos(math.radians(lat0))
    ky = math.radians(1) * m
    to_m = lambda c: (c - (lon0, lat0)) * (kx, ky)

    full = shapely.transform(area, to_m)
    raw = Polygon(shapely.transform(main_deg, to_m).exterior)
    r = SMOOTH_M
    smooth = raw.buffer(r).buffer(-2 * r).buffer(r)
    if smooth.geom_type != "Polygon":
        smooth = max(smooth.geoms, key=lambda p: p.area)
    simple = Polygon(smooth.exterior).simplify(TOLERANCE_M)

    x0, y0, x1, y1 = simple.bounds
    k = LIVE / max(x1 - x0, y1 - y0)
    ox = (BOX - (x1 - x0) * k) / 2
    oy = (BOX - (y1 - y0) * k) / 2
    pts = [(round(ox + (x - x0) * k, 2), round(oy + (y1 - y) * k, 2))
           for x, y in simple.exterior.coords[:-1]]
    d = "M" + "L".join(f"{x:g} {y:g}" for x, y in pts) + "Z"

    with open(dst, "w", encoding="utf-8") as f:
        f.write(f'''<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
  <title>糸満市の輪郭</title>
  <!-- 「国土数値情報（行政区域データ）」2025年1月1日時点・CC BY 4.0（国土交通省）を加工して作成。簡略化しており測量・境界確認には使えない -->
  <path d="{d}"/>
</svg>
''')

    # 簡略線の各点から元の境界までの距離(線がどれだけ動いたか)
    dense = simple.exterior.segmentize(20).coords
    ds = sorted(raw.exterior.distance(Point(c)) for c in dense)
    iou = raw.intersection(simple).area / raw.union(simple).area
    if len(sys.argv) > 3:  # 確認用: 元の境界と簡略線の重ね図
        q = lambda g: "M" + "L".join(f"{ox+(x-x0)*k:.3f} {oy+(y1-y)*k:.3f}" for x, y in g.coords)
        with open(sys.argv[3], "w", encoding="utf-8") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="900" height="900" fill="none">'
                    f'<path d="{q(raw.exterior)}" fill="#bbb"/>'
                    f'<path d="{q(simple.exterior)}" stroke="#d00" stroke-width=".12"/></svg>')
    print(f"面の数 {len(parts)} / 全体 {full.area/1e6:.2f} km2 / 本島側 {raw.area/1e6:.2f} km2")
    print(f"頂点 {len(raw.exterior.coords)-1} -> {len(pts)}")
    print(f"1 ユニット = {1/k:.0f} m / 面積比 {simple.area/raw.area:.3f} / IoU {iou:.3f} / 線のずれ 中央値 {ds[len(ds)//2]:.0f} m・最大 {ds[-1]:.0f} m")


if __name__ == "__main__":
    main(*sys.argv[1:3])
