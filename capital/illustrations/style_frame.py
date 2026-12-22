"""Тестовий кадр стилю: python3 style_frame.py -> style_frame.svg"""
import base64, math, random
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 1080, 1920
INK, CREAM, RED, DRED, YEL, SKIN, SHADE, NAVY = (
    "#1c1210", "#f3e4c4", "#c8362c", "#8e1f1d", "#f0b23a", "#eab087", "#c9825f", "#2b2233")
rnd = random.Random(7)
out = []
add = out.append


def path(d, fill, sw=7, extra=""):
    add(f'<path d="{d}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round" {extra}/>')


def line(d, sw=6, col=INK, extra=""):
    add(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')


def ell(cx, cy, rx, ry, fill, sw=7, extra=""):
    add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" {extra}/>')


def rect(x, y, w, h, fill, sw=6, rx=0):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>')


def fonts():
    css = ""
    for part, rng in (("cyrillic", "U+0400-04FF"), ("latin", "U+0000-00FF")):
        b = base64.b64encode((ROOT / f"fonts/russo-one-{part}-400-normal.woff2").read_bytes()).decode()
        css += f"@font-face{{font-family:Russo;src:url(data:font/woff2;base64,{b}) format('woff2');unicode-range:{rng};}}"
    return css


def background():
    add(f'<rect width="{W}" height="{H}" fill="{RED}"/>')
    cx, cy = 540, 760
    for i in range(0, 36, 2):
        a0, a1 = math.radians(i * 10 - 5), math.radians(i * 10 + 5)
        add(f'<path d="M{cx},{cy} L{cx+2200*math.cos(a0):.0f},{cy+2200*math.sin(a0):.0f} L{cx+2200*math.cos(a1):.0f},{cy+2200*math.sin(a1):.0f}Z" fill="{DRED}"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="470" fill="{YEL}" opacity=".95"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="470" fill="url(#dots)"/>')
    add(f'<circle cx="{cx}" cy="{cy}" r="505" fill="none" stroke="{CREAM}" stroke-width="10"/>')


def coin(x, y, r, rot):
    add(f'<g transform="translate({x},{y}) rotate({rot})">')
    ell(0, 0, r, r * .8, YEL, 5)
    ell(0, 0, r * .68, r * .52, "none", 3)
    add(f'<text y="{r*.3}" font-family="Russo" font-size="{r*.95}" text-anchor="middle" fill="{INK}">$</text></g>')


def title():
    add('<g transform="rotate(-3 540 190)">')
    path("M70,95 L1010,95 L975,195 L1010,295 L70,295 L105,195Z", CREAM, 10)
    line("M135,120 H945 M135,270 H945", 5, RED)
    add(f'<text x="540" y="252" font-family="Russo" font-size="156" text-anchor="middle" fill="{INK}">КАПИТАЛ</text></g>')


def tycoon():
    # плечі та фрак
    path("M80,1400 C90,1120 220,990 390,960 L690,960 C860,990 990,1120 1000,1400Z", NAVY, 9)
    path("M390,960 L540,1330 L690,960Z", CREAM)
    path("M390,960 L320,1010 L395,1070 L350,1105 L540,1340 L470,1110Z", "#3d3150")
    path("M690,960 L760,1010 L685,1070 L730,1105 L540,1340 L610,1110Z", "#3d3150")
    for y in (1140, 1205):
        ell(540, y, 14, 14, INK, 3)
    # вуха та голова
    ell(305, 730, 48, 66, SKIN)
    ell(775, 730, 48, 66, SKIN)
    line("M295,705 q25,20 8,55 M785,705 q-25,20 -8,55", 5)
    path("M340,560 C300,700 290,850 340,940 C390,1030 470,1055 540,1055 C610,1055 690,1030 740,940 C790,850 780,700 740,560Z", SKIN, 9)
    add(f'<path d="M690,580 C740,720 752,860 700,950 C660,1015 600,1040 560,1042 C680,1050 760,960 768,840 C775,740 760,640 737,565Z" fill="{SHADE}"/>')
    # бакенбарди
    path("M342,590 C318,660 315,740 335,800 L362,760 L352,720 L378,690 L372,600Z", "#4a3a38", 6)
    path("M738,590 C762,660 765,740 745,800 L718,760 L728,720 L702,690 L708,600Z", "#4a3a38", 6)
    # підборіддя
    line("M410,985 C470,1020 610,1020 670,985 M455,1022 C500,1040 580,1040 625,1022", 6)
    # очі
    for x in (445, 635):
        path(f"M{x-52},695 Q{x},655 {x+52},695 Q{x},722 {x-52},695Z", CREAM, 6)
        ell(x, 699, 15, 15, INK, 0)
        ell(x + 5, 694, 4, 4, CREAM, 0)
        line(f"M{x-48},728 q48,22 96,0", 4, SHADE)
    path("M370,640 C410,600 470,610 515,668 C460,645 420,650 375,668Z", "#4a3a38", 6)
    path("M710,640 C670,600 610,610 565,668 C620,645 660,650 705,668Z", "#4a3a38", 6)
    # монокль
    ell(635, 697, 72, 68, "#ffffff", 0, 'opacity=".22"')
    ell(635, 697, 72, 68, "none", 17)
    ell(635, 697, 72, 68, "none", 7, f'style="stroke:{YEL}"')
    line("M604,665 q18,-18 40,-16", 8, "#fff")
    line("M706,710 C760,790 720,900 760,1000 C775,1040 800,1060 830,1070", 5, YEL, 'stroke-dasharray="2 11"')
    # рот
    path("M430,890 Q540,930 660,875 Q630,975 540,978 Q460,975 430,890Z", "#57161a")
    path("M444,898 Q540,930 646,884 L636,915 Q540,948 455,920Z", CREAM, 4)
    add(f'<path d="M580,928 L606,922 L603,940 L580,945Z" fill="{YEL}" stroke="{INK}" stroke-width="3"/>')
    # вуса
    path("M540,845 C500,815 440,840 415,875 C385,915 330,900 325,860 C300,930 370,965 430,935 C470,915 500,900 540,890 C580,900 610,915 650,935 C710,965 780,930 755,860 C750,900 695,915 665,875 C640,840 580,815 540,845Z", "#4a3a38", 7)
    # ніс
    path("M515,690 C515,760 468,790 480,835 C492,868 520,850 540,862 C560,850 588,868 600,835 C612,790 565,760 565,690", SKIN, 7)
    add(f'<ellipse cx="528" cy="806" rx="13" ry="22" fill="#f6cdaa"/>')
    # комірець і метелик
    path("M425,1010 L540,1062 L480,1115Z", "#fff6e0", 6)
    path("M655,1010 L540,1062 L600,1115Z", "#fff6e0", 6)
    path("M540,1068 L432,1030 Q412,1085 432,1140 L540,1100 L648,1140 Q668,1085 648,1030Z", YEL, 8)
    rect(512, 1058, 56, 54, "#d8962a", 7, 14)
    # циліндр
    path("M375,585 L352,330 Q540,285 728,330 L705,585Z", NAVY, 9)
    add(f'<path d="M372,360 q18,-12 55,-18 l18,230 -48,4Z" fill="#5a4a6e"/>')
    path("M366,490 Q540,460 714,490 L708,558 Q540,530 372,558Z", YEL, 7)
    path("M270,575 Q540,500 810,575 Q830,625 780,628 Q540,575 300,628 Q250,625 270,575Z", NAVY, 9)
    # сигара
    add('<g transform="rotate(14 660 920)">')
    rect(628, 905, 190, 40, "#8a4b2a", 6, 12)
    rect(690, 905, 34, 40, YEL, 5)
    rect(812, 908, 26, 34, "#ff7a2e", 5, 10)
    add('</g>')


def smoke(x, y, n, s, col=CREAM):
    pts = [(x + i * 18 * s + rnd.uniform(-12, 12), y - i * 52 * s, (26 + i * 9) * s) for i in range(n)]
    for px, py, r in pts:
        ell(px, py, r, r * .85, col, 6)
    for px, py, r in pts:
        ell(px, py, r - 3, r * .85 - 3, col, 0)


def windows(x, y, w, h):
    for yy in range(y + 22, y + h - 20, 38):
        for xx in range(x + 16, x + w - 24, 34):
            if rnd.random() < .7:
                add(f'<rect x="{xx}" y="{yy}" width="17" height="22" fill="{YEL if rnd.random()<.65 else "#5b4660"}"/>')


def city():
    for x, y, w in ((-20, 1300, 150), (130, 1390, 120), (245, 1330, 110), (720, 1345, 110), (830, 1275, 130), (955, 1360, 150)):
        rect(x, y, w, 420, "#3a2a45", 7)
        windows(x, y, w, 330)
    # завод
    for x in (385, 475, 615):
        path(f"M{x},1500 L{x+10},1330 L{x+55},1330 L{x+65},1500Z", DRED, 7)
        rect(x + 4, 1315, 57, 26, CREAM, 6)
    smoke(420, 1282, 3, .8, "#d9c4a4")
    smoke(655, 1282, 3, .8, "#d9c4a4")
    path("M340,1690 L340,1500 L430,1440 L430,1500 L520,1440 L520,1500 L610,1440 L610,1500 L700,1440 L740,1500 L740,1690Z", "#4d2f3d", 8)
    for x in range(365, 720, 62):
        rect(x, 1535, 36, 50, YEL, 5)


def glove(x, flip):
    add(f'<g transform="translate({x},1285) scale({flip},1)">')
    path("M-150,-120 C-90,-170 30,-150 60,-90 L20,40 L-150,20Z", NAVY, 9)
    path("M-45,-112 L45,-130 L75,-20 L-15,0Z", "#fff6e0", 7)
    path("M-20,-20 C60,-60 150,-40 168,20 L172,120 Q150,150 128,120 L122,55 L118,150 Q94,180 72,148 L70,60 L64,160 Q40,190 18,158 L16,62 L8,128 Q-16,152 -34,122 C-52,80 -50,10 -20,-20Z", CREAM, 8)
    line("M20,5 q50,-10 95,10", 5, "#b9a588")
    add('</g>')


def crowd():
    rect(-20, 1735, 1120, 210, INK, 0)
    for row, (y, s, col, n) in enumerate(((1700, .82, "#3b2730", 10), (1790, 1.05, INK, 8))):
        for i in range(n):
            x = i * (1100 / (n - 1)) - 10 + rnd.uniform(-22, 22)
            add(f'<g transform="translate({x:.0f},{y+rnd.uniform(-14,14):.0f}) scale({s})">')
            add(f'<path d="M-72,170 C-70,75 -40,55 0,55 C40,55 70,75 72,170Z" fill="{col}" stroke="{CREAM}" stroke-width="4"/>')
            add(f'<circle cy="18" r="42" fill="{col}" stroke="{CREAM}" stroke-width="4"/>')
            add(f'<path d="M-46,6 C-44,-42 40,-46 46,0 L68,10 Q30,20 -46,6Z" fill="{col}" stroke="{CREAM}" stroke-width="4"/>')
            add('</g>')


def build():
    out.clear()
    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
    add(f'<defs><style>{fonts()}</style>'
        f'<pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="5" cy="5" r="3.2" fill="{RED}" opacity=".28"/></pattern>'
        '<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".75" numOctaves="3" seed="4"/>'
        '<feColorMatrix type="matrix" values="0 0 0 0 .25  0 0 0 0 .17  0 0 0 0 .08  0 0 0 1.3 -.45"/></filter>'
        '<radialGradient id="vig" cx="50%" cy="45%" r="70%"><stop offset="55%" stop-color="#000" stop-opacity="0"/><stop offset="100%" stop-color="#1a0806" stop-opacity=".62"/></radialGradient></defs>')
    background()
    for x, y, r, a in ((95, 520, 46, -18), (985, 455, 56, 22), (70, 850, 36, 30), (1010, 830, 40, -25), (150, 1100, 58, 12), (940, 1090, 48, -10)):
        line(f"M{x},{y-r-20} v-{r*1.6}", 6, CREAM)
        coin(x, y, r, a)
    tycoon()
    smoke(852, 880, 5, .75)
    city()
    glove(175, 1)
    glove(905, -1)
    crowd()
    title()
    add(f'<rect width="{W}" height="{H}" filter="url(#grain)" opacity=".5"/><rect width="{W}" height="{H}" fill="url(#vig)"/></svg>')
    return "".join(out)


if __name__ == "__main__":
    Path(__file__).with_suffix(".svg").write_text(build(), encoding="utf-8")
