"""刺刺 v2：細線淡彩版的 SVG 零件庫（viewBox 700x560，地面 y≈500）。"""
import math

INK = "#3A3835"
SW = 3.2
GREEN = "#DCEBD3"
RIB = "#BCD6B0"
POT = "#F3D6C2"
POT_TXT = "#B07C5E"
BLUSH = "#F4B5B5"
PETAL = "#F6BFCB"
PETAL_C = "#F5DC8A"
RED = "#C9553F"


def st(w=SW):
    return f'stroke="{INK}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"'


def tube(d, w=20, color=GREEN):
    return (f'<path d="{d}" fill="none" {st(w + 2 * SW)}/>'
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>')


def hand(x, y, r=11):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{GREEN}" {st()}/>'


def shadow(cx, cy=503, rx=112, ry=9):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="#000" opacity=".05"/>'


def line(d, w=2.4, color=INK, opacity=1):
    return (f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{opacity}"/>')


def body(cx):
    d = f"M{cx-72} 345 L{cx-72} 188 Q{cx-72} 120 {cx} 120 Q{cx+72} 120 {cx+72} 188 L{cx+72} 345 Z"
    s = f'<path d="{d}" fill="{GREEN}" {st()}/>'
    s += line(f"M{cx-36} 150 Q{cx-43} 245 {cx-36} 338 M{cx+36} 150 Q{cx+43} 245 {cx+36} 338", 3, RIB)
    for dx, y in [(-55, 178), (54, 190), (-53, 298), (52, 290)]:
        x = cx + dx
        s += line(f"M{x} {y} l-6 -7 M{x} {y} l6 -7")
    return s


def face(cx, kind="meh", blush=0.7):
    y = 212
    s = ""
    for e in (cx - 28, cx + 28):
        if kind == "meh":  # 招牌死魚眼
            s += f'<path d="M{e-6} {y} A6 6 0 0 0 {e+6} {y} Z" fill="{INK}"/>' + line(f"M{e-14} {y} L{e+14} {y}", 3)
        elif kind == "happy":
            s += line(f"M{e-11} {y+4} Q{e} {y-8} {e+11} {y+4}", 3)
        elif kind == "sleep":
            s += line(f"M{e-11} {y-2} Q{e} {y+8} {e+11} {y-2}", 3)
        elif kind == "blank":
            s += f'<circle cx="{e}" cy="{y}" r="4.5" fill="{INK}"/>'
    mouth = {"meh": f"M{cx-8} 250 Q{cx} 246 {cx+8} 250", "happy": f"M{cx-9} 245 Q{cx} 254 {cx+9} 245",
             "sleep": f"M{cx-5} 249 Q{cx} 252 {cx+5} 249", "blank": f"M{cx-7} 249 L{cx+7} 249"}[kind]
    s += line(mouth, 3)
    for bx in (cx - 46, cx + 46):
        s += f'<ellipse cx="{bx}" cy="236" rx="12" ry="7" fill="{BLUSH}" opacity="{blush}"/>'
    return s


def pot(cx, label="刺刺"):
    return (f'<path d="M{cx-88} 362 L{cx+88} 362 L{cx+72} 486 Q{cx+70} 497 {cx+60} 497 L{cx-60} 497 '
            f'Q{cx-70} 497 {cx-72} 486 Z" fill="{POT}" {st()}/>'
            f'<rect x="{cx-100}" y="330" width="200" height="34" rx="9" fill="{POT}" {st()}/>'
            f'<text x="{cx}" y="444" text-anchor="middle" font-family="Iansui" font-size="26" fill="{POT_TXT}">{label}</text>')


def flower(x, y, r=9):
    s = ""
    for i in range(5):
        a = math.radians(-90 + i * 72)
        s += (f'<circle cx="{x + 1.1 * r * math.cos(a):.1f}" cy="{y + 1.1 * r * math.sin(a):.1f}" r="{r}" '
              f'fill="{PETAL}" {st(2.4)}/>')
    return s + f'<circle cx="{x}" cy="{y}" r="{r * 0.6:.1f}" fill="{PETAL_C}" {st(2.4)}/>'


def snowflake(x, y, s=11, color="#9DC0DA"):
    out = ""
    for ang in (90, 30, -30):
        a = math.radians(ang)
        dx, dy = s * math.cos(a), s * math.sin(a)
        out += line(f"M{x-dx:.1f} {y-dy:.1f} L{x+dx:.1f} {y+dy:.1f}", 2.6, color)
    return out


def drop(x, y, color="#BFDDF0"):
    return f'<path d="M{x} {y} Q{x-10} {y+16} {x} {y+22} Q{x+10} {y+16} {x} {y} Z" fill="{color}" {st(2.4)}/>'


def text(x, y, t, size=28, color=INK, family="Iansui", anchor="middle", rotate=0, opacity=1):
    rot = f' transform="rotate({rotate} {x} {y})"' if rotate else ""
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{family}" font-size="{size}" '
            f'fill="{color}" opacity="{opacity}"{rot}>{t}</text>')


def cactus(cx, face_kind="meh", back="", front="", hat="", flower_at=None, blush=0.7, with_shadow=True):
    """back=身體後面（手臂）；front=身體與盆子前面（道具、手、圍巾）。"""
    fl = "" if flower_at is False else flower(*(flower_at or (cx + 30, 124)))
    return ((shadow(cx) if with_shadow else "") + back + body(cx) + face(cx, face_kind, blush) + pot(cx)
            + fl + hat + front)


DEFS = ('<pattern id="net" width="18" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        '<rect width="18" height="18" fill="#F7EBCF"/><path d="M0 0 V18 M0 0 H18" stroke="#D8C092" stroke-width="2"/></pattern>'
        '<pattern id="stripe" width="16" height="16" patternUnits="userSpaceOnUse">'
        '<rect width="16" height="16" fill="#CFE0EE"/><rect width="8" height="16" fill="#F3F7FA"/></pattern>')


def svg_wrap(inner, w=700, h=560, wobble=2.0, seed=7):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="100%" height="100%">'
            f'<defs><filter id="wob" x="-5%" y="-5%" width="110%" height="110%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves="2" seed="{seed}"/>'
            f'<feDisplacementMap in="SourceGraphic" scale="{wobble}" xChannelSelector="R" yChannelSelector="G"/>'
            f'</filter>{DEFS}</defs><g filter="url(#wob)">{inner}</g></svg>')
