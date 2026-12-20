"""範例：每天照這個格式寫 cizi/code/today.py（改 DATE、pose() 和 SPEC 的內容；一次輸出一般卡片和小工具版）。

道具上的字要夠大：text() 的 size 至少 28，顏色用深一點的（不要淺灰），在手機小工具上才看得清楚。
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cactus2 import *  # noqa: F401,F403,E402
from make_card2 import render  # noqa: E402
from make_widget import render_widget  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
DATE = "2026-12-01"


def pose():
    # 範例（12/1 試作）：紅包袋上的「獎金」被劃掉改成「將盡」——圖要把句子演出來
    cx = 290
    back = tube(f"M{cx-58} 262 Q{cx-88} 270 {cx-96} 302") + tube(f"M{cx+58} 262 Q{cx+92} 262 {cx+114} 292")
    x0, x1, y0, y1 = cx + 112, cx + 222, 206, 404
    mid = (x0 + x1) // 2
    env = (f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}" rx="6" fill="#F6CFC7" {st()}/>'
           + f'<path d="M{x0} {y0+3} L{mid} {y0+40} L{x1} {y0+3}" fill="#F1BCB1" {st(2.6)}/>'
           + text(mid, 292, "年終", 36, "#9C3B2F") + text(mid + 2, 334, "將盡", 30, RED, rotate=-7)
           + line(f"M{mid-12} 346 L{mid} 338 L{mid+12} 346", 2.6, RED)
           + text(mid, 384, "獎金", 36, "#9C3B2F") + line(f"M{x0+14} 374 L{x1-14} 368", 3.2, RED))
    return svg_wrap(cactus(cx, "meh", back=back, front=env + hand(cx + 114, 294) + drop(cx - 92, 150)), seed=4)


SPEC = {"date": DATE, "quote": ["別人領的是年終獎金，", "我領到的是年終將盡。"],
        "yi": "倒數計時", "ji": "打聽年終", "holiday": None, "red": False, "svg": pose(),
        "out": os.path.join(OUT, f"{DATE}.png"), "widget_out": os.path.join(OUT, "widget", f"{DATE}.png")}

if __name__ == "__main__":
    render(SPEC)          # 一般卡片 2160x2700 → cizi/out/日期.png
    render_widget(SPEC)   # 小工具版 1620x1701 → cizi/out/widget/日期.png
