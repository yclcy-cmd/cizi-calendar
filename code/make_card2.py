"""刺刺日曆卡：1080x1350 版面、以 2 倍輸出成 2160x2700 PNG（HTML → Chrome 截圖）。資料夾結構：cizi/{code,fonts,pylib,out}
spec：date "YYYY-MM-DD"、quote [兩行]、yi、ji、svg（viewBox 700x560）、out、holiday（選填）、red（選填，國定假日 True）
"""
import datetime
import html
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "pylib"))
from lunar_python import Solar  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

FONT_DIR = os.path.join(ROOT, "fonts", "node_modules", "@fontsource")
TRAD = {"惊蛰": "驚蟄", "谷雨": "穀雨", "小满": "小滿", "芒种": "芒種", "处暑": "處暑", "DONG_ZHI": "冬至",
        "XIAO_HAN": "小寒", "DA_HAN": "大寒", "LI_CHUN": "立春", "YU_SHUI": "雨水", "JING_ZHE": "驚蟄", "DA_XUE": "大雪"}
MONTH_TRAD = {"冬": "十一", "腊": "十二", "闰": "閏"}
WEEK_ZH = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
MONTH_EN = ["JAN.", "FEB.", "MAR.", "APR.", "MAY", "JUN.", "JUL.", "AUG.", "SEP.", "OCT.", "NOV.", "DEC."]
START = datetime.date(2026, 12, 1)  # No.001


def trad(s):
    for k, v in TRAD.items():
        s = s.replace(k, v)
    return s


def lunar_info(d):
    lunar = Solar.fromYmd(d.year, d.month, d.day).getLunar()
    month = lunar.getMonthInChinese()
    for k, v in MONTH_TRAD.items():
        month = month.replace(k, v)
    lunar_txt = f"農曆{month}月{lunar.getDayInChinese()}"
    if lunar.getJieQi():
        return lunar_txt, f"今日{trad(lunar.getJieQi())}"
    nxt = lunar.getNextJieQi()
    ns = nxt.getSolar()
    days = (datetime.date(ns.getYear(), ns.getMonth(), ns.getDay()) - d).days
    return lunar_txt, f"距{trad(nxt.getName())} {days} 天"


def build_html(spec):
    d = datetime.date.fromisoformat(spec["date"])
    wd = d.weekday()
    num_color = "#C9553F" if (spec.get("red") or wd == 6) else ("#4F7697" if wd == 5 else "#3A3835")
    lunar_txt, jq_txt = lunar_info(d)
    third = html.escape(spec["holiday"]) if spec.get("holiday") else jq_txt
    quote = "<br>".join(html.escape(x) for x in spec["quote"])
    no = spec.get("no") or (d - START).days + 1
    return f"""<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="file://{FONT_DIR}/iansui/400.css">
<link rel="stylesheet" href="file://{FONT_DIR}/jost/200.css">
<link rel="stylesheet" href="file://{FONT_DIR}/jost/300.css">
<style>
*{{box-sizing:border-box}} body{{margin:0;width:1080px;height:1350px;background:#FCFBF8}}
.card{{position:relative;width:1080px;height:1350px;background:#FCFBF8;overflow:hidden;color:#3A3835;box-shadow:inset 0 0 120px rgba(120,100,70,.06)}}
.perf{{position:absolute;top:30px;left:40px;right:40px;height:10px;background:radial-gradient(circle,#ECE6DB 3.5px,transparent 4.5px) 0 0/24px 10px repeat-x}}
.dateblk{{position:absolute;top:92px;left:92px;font-family:Jost}}
.mon{{font-weight:300;font-size:32px;letter-spacing:7px;color:#5A5651}}
.num{{font-weight:200;font-size:150px;line-height:.9;color:{num_color};margin-top:12px;letter-spacing:2px}}
.info{{position:absolute;top:104px;right:92px;text-align:right;font-family:Iansui}}
.dow{{font-size:36px}} .lun{{font-size:30px;color:#6B6762;margin-top:12px}} .jq{{font-size:28px;color:#857F75;margin-top:6px}}
.ill{{position:absolute;top:300px;left:120px;width:840px;height:672px}}
.quote{{position:absolute;top:992px;left:70px;right:70px;text-align:center;font-family:Iansui;font-size:54px;line-height:1.66}}
.yiji{{position:absolute;top:1196px;left:0;right:0;display:flex;justify-content:center;gap:52px;font-family:Iansui;font-size:32px;color:#6F6A62;align-items:center}}
.yiji span.t{{display:inline-flex;align-items:center;justify-content:center;width:44px;height:44px;border-radius:50%;color:#fff;margin-right:12px;font-size:26px}}
.yi{{background:#8DB38A}} .ji{{background:#D98A7C}}
.foot{{position:absolute;bottom:40px;left:0;right:0;text-align:center;font-size:24px;color:#A39D92;letter-spacing:4px}}
.foot .z{{font-family:Iansui}} .foot .n{{font-family:Jost;font-weight:300}}
.grain{{position:absolute;inset:0;mix-blend-mode:multiply;pointer-events:none}}
</style></head><body><div class="card"><div class="perf"></div>
<div class="dateblk"><div class="mon">{MONTH_EN[d.month-1]}&nbsp;{d.year}</div><div class="num">{d.day:02d}</div></div>
<div class="info"><div class="dow">{WEEK_ZH[wd]}</div><div class="lun">{lunar_txt}</div><div class="jq">{third}</div></div>
<div class="ill">{spec["svg"]}</div>
<div class="quote">{quote}</div>
<div class="yiji"><div><span class="t yi">宜</span>{html.escape(spec["yi"])}</div><div><span class="t ji">忌</span>{html.escape(spec["ji"])}</div></div>
<div class="foot"><span class="z">刺刺日曆</span><span class="n">&nbsp;·&nbsp;No.{no:03d}</span></div>
<svg class="grain" width="1080" height="1350"><filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".8" numOctaves="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter><rect width="1080" height="1350" filter="url(#n)" opacity=".05"/></svg>
</div></body></html>"""


FIT_JS = """() => {
  const svg = document.querySelector('.ill svg'); if (!svg) return;
  const b = svg.querySelector('g').getBBox(); const pad = 20;
  let x = b.x - pad, y = b.y - pad, w = b.width + 2 * pad, h = b.height + 2 * pad;
  const W = 840, H = 672, cap = 1.45;
  if (Math.min(W / w, H / h) > cap) { const nw = W / cap, nh = H / cap; x -= (nw - w) / 2; y -= (nh - h); w = nw; h = nh; }
  svg.setAttribute('viewBox', `${x} ${y} ${w} ${h}`); svg.setAttribute('preserveAspectRatio', 'xMidYMax meet'); }"""


CHROME = "/usr/bin/google-chrome"
SCALE = 2  # 輸出倍率：版面 1080x1350，實際輸出 2160x2700，放大看小字才清楚


def launch_browser(p):
    """有系統 Chrome 就用它；沒有就改用 Playwright 自帶的 Chromium（要先跑 python3 -m playwright install chromium）。"""
    kw = {"args": ["--no-sandbox", "--allow-file-access-from-files"]}
    if os.path.exists(CHROME):
        kw["executable_path"] = CHROME
    return p.chromium.launch(**kw)


def render(spec):
    os.makedirs(os.path.dirname(spec["out"]), exist_ok=True)
    html_path = os.path.splitext(spec["out"])[0] + ".html"
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(build_html(spec))
    with sync_playwright() as p:
        browser = launch_browser(p)
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=SCALE)
        page.goto("file://" + html_path)
        page.evaluate("""async () => { const t = document.body.textContent;
            await document.fonts.load('54px Iansui', t); await document.fonts.load('300 30px Jost', t);
            await document.fonts.load('200 150px Jost', '0123456789'); await document.fonts.ready; }""")
        page.evaluate(FIT_JS)
        page.wait_for_timeout(400)
        page.screenshot(path=spec["out"])
        browser.close()
    print("wrote", spec["out"])
