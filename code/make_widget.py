"""刺刺日曆「小工具版」：1080x1134 PNG（iPhone 大型小工具的比例），和 make_card2.py 放同一個資料夾。
spec 和 make_card2 相同（date、quote、yi、ji、svg、holiday、red）；輸出到 spec["widget_out"]，
沒給就存成 cizi/out/widget/日期.png。字比一般卡片大，放在手機桌面上也看得清楚。
"""
import datetime
import html
import os

from make_card2 import FONT_DIR, MONTH_EN, WEEK_ZH, lunar_info
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1134
ILL = dict(top=246, left=72, w=936, h=520)


def build_widget_html(spec):
    d = datetime.date.fromisoformat(spec["date"])
    wd = d.weekday()
    num_color = "#C9553F" if (spec.get("red") or wd == 6) else ("#4F7697" if wd == 5 else "#3A3835")
    lunar_txt, jq_txt = lunar_info(d)
    third = html.escape(spec["holiday"]) if spec.get("holiday") else jq_txt
    quote = "<br>".join(html.escape(x) for x in spec["quote"])
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="file://{FONT_DIR}/iansui/400.css">
<link rel="stylesheet" href="file://{FONT_DIR}/jost/200.css">
<link rel="stylesheet" href="file://{FONT_DIR}/jost/300.css">
<style>
*{{box-sizing:border-box}} body{{margin:0;width:{W}px;height:{H}px;background:#FCFBF8}}
.card{{position:relative;width:{W}px;height:{H}px;background:#FCFBF8;overflow:hidden;color:#3A3835;box-shadow:inset 0 0 110px rgba(120,100,70,.06)}}
.dateblk{{position:absolute;top:64px;left:84px;font-family:Jost}}
.mon{{font-weight:300;font-size:30px;letter-spacing:6px;color:#6B6762}}
.num{{font-weight:200;font-size:156px;line-height:.9;color:{num_color};margin-top:10px;letter-spacing:2px}}
.info{{position:absolute;top:74px;right:84px;text-align:right;font-family:Iansui}}
.dow{{font-size:38px}} .lun{{font-size:29px;color:#7A766F;margin-top:12px}} .jq{{font-size:27px;color:#A29D93;margin-top:6px}}
.ill{{position:absolute;top:{ILL["top"]}px;left:{ILL["left"]}px;width:{ILL["w"]}px;height:{ILL["h"]}px}}
.quote{{position:absolute;top:790px;left:60px;right:60px;text-align:center;font-family:Iansui;font-size:54px;line-height:1.6;white-space:nowrap}}
.yiji{{position:absolute;top:996px;left:0;right:0;display:flex;justify-content:center;gap:56px;font-family:Iansui;font-size:31px;color:#8A857C;align-items:center}}
.yiji span.t{{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;color:#fff;margin-right:12px;font-size:25px}}
.yi{{background:#8DB38A}} .ji{{background:#D98A7C}}
.grain{{position:absolute;inset:0;mix-blend-mode:multiply;pointer-events:none}}
</style></head><body><div class="card">
<div class="dateblk"><div class="mon">{MONTH_EN[d.month-1]}&nbsp;{d.year}</div><div class="num">{d.day:02d}</div></div>
<div class="info"><div class="dow">{WEEK_ZH[wd]}</div><div class="lun">{lunar_txt}</div><div class="jq">{third}</div></div>
<div class="ill">{spec["svg"]}</div>
<div class="quote">{quote}</div>
<div class="yiji"><div><span class="t yi">宜</span>{html.escape(spec["yi"])}</div><div><span class="t ji">忌</span>{html.escape(spec["ji"])}</div></div>
<svg class="grain" width="{W}" height="{H}"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter><rect width="{W}" height="{H}" filter="url(#n)" opacity=".05"/></svg>
</div></body></html>"""


# 圖：依內容自動縮放、置中、貼齊下緣；句子：太長就自動縮小字級，不會超出邊界
FIT_JS = """([W, H]) => {
  const svg = document.querySelector('.ill svg');
  if (svg) {
    const b = svg.querySelector('g').getBBox(); const pad = 20, cap = 1.45;
    let x = b.x - pad, y = b.y - pad, w = b.width + 2 * pad, h = b.height + 2 * pad;
    if (Math.min(W / w, H / h) > cap) { const nw = W / cap, nh = H / cap; x -= (nw - w) / 2; y -= (nh - h); w = nw; h = nh; }
    svg.setAttribute('viewBox', `${x} ${y} ${w} ${h}`); svg.setAttribute('preserveAspectRatio', 'xMidYMax meet');
  }
  const q = document.querySelector('.quote'); let fs = 54;
  while (q.scrollWidth > q.clientWidth && fs > 38) { fs -= 2; q.style.fontSize = fs + 'px'; }
  return fs; }"""


def render_widget(spec):
    out = spec.get("widget_out") or os.path.join(ROOT, "out", "widget", f'{spec["date"]}.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    html_path = os.path.splitext(out)[0] + ".html"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(build_widget_html(spec))
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path="/usr/bin/google-chrome",
                                    args=["--no-sandbox", "--allow-file-access-from-files"])
        page = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        page.goto("file://" + html_path)
        page.evaluate("""async () => { const t = document.body.textContent;
            await document.fonts.load('54px Iansui', t); await document.fonts.load('300 30px Jost', t);
            await document.fonts.load('200 156px Jost', '0123456789'); await document.fonts.ready; }""")
        fs = page.evaluate(FIT_JS, [ILL["w"], ILL["h"]])
        page.wait_for_timeout(400)
        page.screenshot(path=out)
        browser.close()
    os.remove(html_path)
    print("wrote", out, f"(句子字級 {fs}px)")
    return out
