"""Draws every image of the plugin. Original artwork only."""
import math, os, numpy as np, cairocffi as cairo
from PIL import Image
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "com.rucan69.tavernbar.sdPlugin", "imgs")
OUT = os.environ.get("ART_OUT", ROOT + "/art"); K = int(os.environ.get("ART_SCALE", 1)); W, H = 232, 50; PI = math.pi
def surf(w, h, k=K):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(w*k), int(h*k)); c = cairo.Context(s); c.scale(k, k); return s, c
def lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, c in stops: g.add_color_stop_rgba(o, *[v/255 for v in c[:3]], c[3] if len(c) > 3 else 1)
    return g
def grain(s, g, amount):
    """Leather grain, enlarged with the surface for the store images."""
    g = np.asarray(Image.fromarray(g.astype(np.float32)).resize((W*K, H*K), Image.BICUBIC)) if K > 1 else g
    s.flush(); a = np.frombuffer(s.get_data(), np.uint8).reshape(H*K, s.get_stride()//4, 4)
    a[:, :W*K, :3] = np.clip(a[:, :W*K, :3] + (g*amount)[..., None], 0, 255).astype(np.uint8); s.mark_dirty()
def rgb(c, col, a=1): c.set_source_rgba(*[v/255 for v in col], a)
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -PI/2, 0); c.arc(x+w-r, y+h-r, r, 0, PI/2)
    c.arc(x+r, y+h-r, r, PI/2, PI); c.arc(x+r, y+r, r, PI, 1.5*PI); c.close_path()
def crescent(c, x, y, r, src):
    c.push_group(); c.arc(x, y, r, 0, 7); c.set_source(src); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); c.arc(x+r*.48, y-r*.32, r*.86, 0, 7); c.fill(); c.pop_group_to_source(); c.paint()
def sun(c, x, y, r, disc, ray, n=12):
    for i in range(n):
        t = i*2*PI/n; c.move_to(x+r*1.27*math.cos(t), y+r*1.27*math.sin(t)); c.line_to(x+r*1.7*math.cos(t), y+r*1.7*math.sin(t))
    rgb(c, ray, .85); c.set_line_width(1.6); c.stroke(); c.arc(x, y, r, 0, 7); c.set_source(disc); c.fill()
SKIES = ("dawn", "day", "dusk", "night")

# ---- tavern
BRONZE = [(0, (246, 214, 138)), (.3, (176, 124, 56)), (.62, (104, 66, 26)), (1, (58, 34, 14))]
rng = np.random.default_rng(7)
for n, col in enumerate([(96, 62, 26), (44, 74, 34), (104, 26, 20), (30, 58, 104), (84, 40, 96)], 1):
    s, c = surf(W, H)
    c.set_source(lin(0, 0, 0, H, [(0, [v*.95 for v in col]), (.5, [v*.5 for v in col]), (1, [v*.26 for v in col])])); c.paint()
    g = rng.normal(0, 1, (H, W)); g = (g + np.roll(g, 1, 1) + np.roll(g, 1, 0))/3
    grain(s, g, 9)
    r = cairo.RadialGradient(116, 22, 20, 116, 25, 130); r.add_color_stop_rgba(0, 0, 0, 0, 0); r.add_color_stop_rgba(1, 0, 0, 0, .55); c.set_source(r); c.paint()
    c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(0, 0, W, H); rrect(c, 3, 3, W-6, H-6, 3); c.set_source(lin(0, 0, 0, H, BRONZE)); c.fill()
    c.set_line_width(1); rrect(c, 3.5, 3.5, W-7, H-7, 3); c.set_source_rgba(0, 0, 0, .75); c.stroke()
    for y in (5.5, H-5.5):
        c.arc(W-5.5, y, 3.2, 0, 7); c.set_source(lin(0, y-3, 0, y+3, BRONZE)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, .7); c.set_line_width(.8); c.stroke()
    s.write_to_png(f"{OUT}/tavern-bg-{n}.png")
SKY = {"dawn": [(0, (58, 56, 120)), (.55, (226, 118, 84)), (1, (255, 206, 120))], "day": [(0, (44, 116, 206)), (1, (170, 220, 250))],
       "dusk": [(0, (44, 24, 82)), (.55, (188, 62, 60)), (1, (250, 160, 70))], "night": [(0, (8, 10, 38)), (1, (36, 46, 104))]}
GOLD = lambda y: lin(18, y-8, 32, y+8, [(0, (255, 250, 190)), (1, (255, 178, 48))])
MOON = lin(18, 13, 34, 31, [(0, (255, 255, 240)), (1, (184, 196, 230))])
STARS = ((14, 16, .9), (20, 11, .7), (12, 26, .7), (36, 34, .8), (33, 12, .7), (39, 22, .9), (18, 34, .6))
def tavern_dial(c, k):
    c.arc(25, 25, 24, 0, 7); c.set_source(lin(0, 1, 0, 49, BRONZE)); c.fill_preserve(); c.set_source_rgba(0, 0, 0, .8); c.set_line_width(1); c.stroke()
    c.arc(25, 25, 19.5, 0, 7); c.set_source_rgba(0, 0, 0, .85); c.fill()
    c.save(); c.arc(25, 25, 18.5, 0, 7); c.clip(); c.set_source(lin(0, 6, 0, 44, SKY[k])); c.paint()
    if k == "night":
        for x, y, r in STARS: c.arc(x, y, r, 0, 7); c.set_source_rgba(1, 1, 1, .9); c.fill()
        crescent(c, 26, 22, 9.5, MOON)
    else: y = 21 if k == "day" else 29; sun(c, 25, y, 8.3, GOLD(y), (255, 235, 128))
    c.move_to(0, 50); c.line_to(0, 37); c.curve_to(10, 30, 17, 33, 23, 37); c.curve_to(30, 41, 37, 31, 50, 35); c.line_to(50, 50); c.close_path()
    c.set_source(lin(0, 32, 0, 44, [(0, (16, 24, 44)), (1, (4, 6, 14))] if k == "night" else [(0, (30, 58, 36)), (1, (10, 20, 14))])); c.fill(); c.restore()
    for t in range(4):
        a = t*PI/2+PI/4; c.arc(25+21.8*math.cos(a), 25+21.8*math.sin(a), 1.5, 0, 7); c.set_source_rgb(1, .87, .55); c.fill_preserve(); c.set_source_rgba(0, 0, 0, .7); c.set_line_width(.6); c.stroke()

# ---- shared pieces of the other themes
def base(col, top=.95, mid=.5, low=.24):
    s, c = surf(W, H); c.set_source(lin(0, 0, 0, H, [(0, [v*top for v in col]), (.5, [v*mid for v in col]), (1, [v*low for v in col])])); c.paint(); return s, c
def vignette(c, a=.5):
    r = cairo.RadialGradient(130, 22, 20, 130, 25, 130); r.add_color_stop_rgba(0, 0, 0, 0, 0); r.add_color_stop_rgba(1, 0, 0, 0, a); c.set_source(r); c.paint()
def frame(c, metal, w=3, r=3):
    c.save(); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD); c.rectangle(0, 0, W, H); rrect(c, w, w, W-2*w, H-2*w, r); c.set_source(lin(0, 0, 0, H, metal)); c.fill(); c.restore()
    rrect(c, w+.5, w+.5, W-2*w-1, H-2*w-1, r); c.set_source_rgba(0, 0, 0, .75); c.set_line_width(1); c.stroke()
def poly(c, pts): c.move_to(*pts[0]); [c.line_to(*q) for q in pts[1:]]; c.close_path()
def scene(c, k, skies, ground, land, stars=(255, 255, 255), moon=MOON, disc=GOLD, ray=(255, 235, 128)):
    """Sky, sun or moon, then the silhouette of the theme, inside the dial."""
    c.save(); c.arc(25, 25, 18.5, 0, 7); c.clip(); c.set_source(lin(0, 6, 0, 44, skies[k])); c.paint()
    if k == "night":
        for x, y, r in STARS: c.arc(x, y, r, 0, 7); rgb(c, stars, .9); c.fill()
        crescent(c, 26, 20, 8.6, moon)
    else: y = 19 if k == "day" else 26; sun(c, 25, y, 7.4, disc(y), ray)
    land(c); c.set_source(lin(0, 26, 0, 44, ground)); c.fill(); c.restore()
def hole(c): c.arc(25, 25, 19.5, 0, 7); c.set_source_rgba(0, 0, 0, .85); c.fill()
def edge(c, a=.8): c.set_source_rgba(0, 0, 0, a); c.set_line_width(1); c.stroke()

# ---- elf: moonlit forest, silver and leaves
SILVER = [(0, (232, 250, 240)), (.35, (132, 176, 160)), (.7, (58, 96, 88)), (1, (24, 46, 44))]
re_ = np.random.default_rng(5)
def leaf(c, x, y, L, ang):
    c.save(); c.translate(x, y); c.rotate(ang); c.move_to(0, 0); c.curve_to(L*.3, -L*.42, L*.75, -L*.3, L, 0); c.curve_to(L*.75, L*.3, L*.3, L*.42, 0, 0); c.restore()
for n, col in enumerate([(30, 92, 74), (72, 54, 128), (24, 84, 112), (74, 100, 34), (112, 48, 104)], 1):
    s, c = base(col)
    for x in np.arange(56, 232, 15):
        w = re_.uniform(2, 5); c.rectangle(x+re_.uniform(-4, 4), 0, w, H)
    c.set_source_rgba(0, 0, 0, .2); c.fill()
    for _ in range(26):
        x, y, r = re_.uniform(50, 226), re_.uniform(6, 44), re_.uniform(.6, 1.5)
        c.arc(x, y, r*2.4, 0, 7); c.set_source_rgba(.75, 1, .85, .10); c.fill(); c.arc(x, y, r*.7, 0, 7); c.set_source_rgba(.85, 1, .9, .55); c.fill()
    vignette(c, .4); frame(c, SILVER, 2.4, 5)
    c.move_to(118, H-2.5)
    for i in range(6): c.curve_to(124+i*13, H-7, 126+i*13, H+1, 131+i*13, H-2.5)
    c.set_source(lin(0, 40, 0, 50, SILVER)); c.set_line_width(1.2); c.stroke()
    for i, x in enumerate(range(122, 194, 9)): leaf(c, x, H-3.5, 6.5, -.9 if i % 2 else -2.2); c.set_source(lin(0, 38, 0, 48, [(0, (190, 240, 170)), (1, (60, 130, 90))])); c.fill()
    for x, a in ((228, 2.6), (228, 2.0), (221, 2.9)): leaf(c, x, 3, 8, a); c.set_source(lin(0, 0, 0, 10, [(0, (210, 250, 190)), (1, (70, 140, 96))])); c.fill()
    s.write_to_png(f"{OUT}/elf-bg-{n}.png")
ELFSKY = {"dawn": [(0, (70, 70, 140)), (.6, (222, 150, 170)), (1, (255, 220, 170))], "day": [(0, (60, 150, 170)), (1, (200, 240, 200))],
          "dusk": [(0, (50, 30, 100)), (.6, (170, 80, 140)), (1, (250, 170, 120))], "night": [(0, (10, 14, 48)), (1, (40, 80, 110))]}
def firs(c):
    for x, h in ((9, 15), (16, 21), (23, 13), (31, 18), (38, 23), (44, 14)):
        for j in range(3): y = 46-h+j*h*.25; w = 2.6+j*1.5; poly(c, [(x, y), (x+w, y+h*.38), (x-w, y+h*.38)])
    c.rectangle(0, 40, 50, 10)
def elf_dial(c, k):
    for i in range(8):
        a = i*PI/4+PI/8; leaf(c, 25+17*math.cos(a), 25+17*math.sin(a), 8.2, a); c.set_source(lin(0, 2, 0, 48, [(0, (200, 245, 180)), (1, (50, 116, 84))])); c.fill_preserve(); c.set_source_rgba(0, .1, .06, .8); c.set_line_width(.7); c.stroke()
    c.arc(25, 25, 22, 0, 7); c.set_source(lin(0, 3, 0, 47, SILVER)); c.fill_preserve(); edge(c); hole(c)
    scene(c, k, ELFSKY, [(0, (14, 60, 50)), (1, (4, 20, 20))], firs)

# ---- dwarf: carved stone, iron and lava
IRON = [(0, (196, 190, 182)), (.3, (120, 114, 108)), (.7, (64, 60, 58)), (1, (30, 28, 28))]
rd = np.random.default_rng(9)
for n, col in enumerate([(96, 88, 82), (112, 78, 50), (108, 50, 38), (62, 82, 100), (84, 92, 62)], 1):
    s, c = base(col, .9, .62, .4)
    for row, y in enumerate((3, 14, 25, 36)):
        x = 44-(row % 2)*13
        while x < W:
            w = rd.uniform(22, 32); rrect(c, x+.7, y+.7, w-1.4, 9.8, 1.4); d = rd.uniform(-.05, .09); c.set_source_rgba(*((1, 1, 1, d) if d > 0 else (0, 0, 0, -d*2))); c.fill_preserve()
            c.set_source_rgba(0, 0, 0, .42); c.set_line_width(1); c.stroke(); c.move_to(x+2, y+1.7); c.line_to(x+w-2, y+1.7); c.set_source_rgba(1, 1, 1, .13); c.set_line_width(.8); c.stroke(); x += w
    vignette(c, .45)
    g = lin(0, 30, 0, H, [(0, (255, 110, 20, 0)), (1, (255, 110, 20, .5))]); c.rectangle(0, 30, W, 20); c.set_source(g); c.fill()
    frame(c, IRON, 3.2, 1)
    c.rectangle(52, H-3.4, W-60, 1.8); c.set_source(lin(52, 0, W-8, 0, [(0, (255, 90, 10)), (.25, (255, 214, 90)), (.5, (255, 110, 20)), (.8, (255, 222, 110)), (1, (255, 90, 10))])); c.fill()
    for x in range(58, 232, 28): c.arc(x, 1.7, 1.1, 0, 7); c.set_source_rgb(.86, .82, .76); c.fill_preserve(); c.set_source_rgba(0, 0, 0, .7); c.set_line_width(.5); c.stroke()
    s.write_to_png(f"{OUT}/dwarf-bg-{n}.png")
DWSKY = {"dawn": [(0, (70, 66, 96)), (.6, (220, 130, 80)), (1, (255, 200, 120))], "day": [(0, (70, 120, 170)), (1, (200, 220, 230))],
         "dusk": [(0, (60, 26, 40)), (.6, (200, 70, 30)), (1, (255, 160, 60))], "night": [(0, (12, 12, 26)), (1, (52, 48, 76))]}
def peaks(c): poly(c, [(0, 50), (0, 40), (9, 30), (14, 35), (23, 24), (31, 34), (37, 28), (50, 41), (50, 50)])
def octo(c, r): poly(c, [(25+r*math.cos(PI/8+i*PI/4), 25+r*math.sin(PI/8+i*PI/4)) for i in range(8)])
def dwarf_dial(c, k):
    octo(c, 25); c.set_source(lin(0, 1, 0, 49, IRON)); c.fill_preserve(); edge(c)
    for i in range(8):
        a = PI/8+i*PI/4; c.arc(25+22*math.cos(a), 25+22*math.sin(a), 1.35, 0, 7); c.set_source_rgb(1, .6, .2); c.fill_preserve(); c.set_source_rgba(0, 0, 0, .8); c.set_line_width(.6); c.stroke()
    hole(c); scene(c, k, DWSKY, [(0, (74, 66, 66)), (1, (22, 18, 20))], peaks)
    c.save(); c.arc(25, 25, 18.5, 0, 7); c.clip(); poly(c, [(20, 30), (23, 24), (26.5, 28.5), (24, 30.5), (22.5, 28.8)]); c.set_source_rgba(1, 1, 1, .85); c.fill()
    c.rectangle(5, 34, 40, 12); c.set_source(lin(0, 34, 0, 44, [(0, (255, 100, 10, 0)), (1, (255, 130, 20, .95))])); c.fill(); c.restore()

# ---- camp: hide, stitches, wood and tusks
WOOD = [(0, (178, 120, 70)), (.4, (112, 68, 36)), (1, (44, 24, 14))]
BONE = [(0, (255, 248, 222)), (1, (176, 150, 108))]
rc = np.random.default_rng(4)
for n, col in enumerate([(134, 36, 24), (120, 78, 32), (90, 24, 30), (66, 80, 40), (120, 56, 20)], 1):
    s, c = base(col, .95, .58, .28)
    g = rc.normal(0, 1, (H, W)); g = (g+np.roll(g, 1, 1)+np.roll(g, 2, 1)+np.roll(g, 1, 0))/4
    grain(s, g, 13)
    vignette(c, .55); frame(c, WOOD, 3.4, 2)
    for x in range(56, 226, 9):
        for y in ((6.4, H-6.4) if x < 192 else (6.4,)): c.move_to(x, y-1); c.line_to(x+4.5, y+1)
    c.set_source_rgba(.95, .82, .6, .6); c.set_line_width(1.1); c.stroke()
    for x in (92, 160):
        for d in (0, 2.6, 5.2): c.move_to(x+d, -.5); c.line_to(x+d+1.6, 4)
    c.set_source_rgb(.86, .72, .48); c.set_line_width(1.4); c.stroke()
    for y, sg in ((0, 1), (H, -1)): c.move_to(W, y); c.curve_to(W-3, y+sg*1, W-9, y+sg*3, W-12, y+sg*9); c.curve_to(W-7, y+sg*7, W-2, y+sg*6, W, y+sg*7); c.close_path(); c.set_source(lin(W-12, 0, W, 0, BONE)); c.fill_preserve(); edge(c, .7)
    s.write_to_png(f"{OUT}/camp-bg-{n}.png")
CSKY = {"dawn": [(0, (84, 40, 60)), (.6, (222, 104, 60)), (1, (255, 200, 110))], "day": [(0, (196, 120, 60)), (1, (255, 224, 160))],
        "dusk": [(0, (50, 12, 26)), (.6, (176, 34, 24)), (1, (250, 130, 50))], "night": [(0, (22, 8, 22)), (1, (84, 30, 40))]}
def stakes(c):
    for i, x in enumerate(range(5, 48, 5)): h = 31+(i*7 % 5); poly(c, [(x, 50), (x, h), (x+2.2, h-4), (x+4.4, h), (x+4.4, 50)])
def camp_dial(c, k):
    for i in range(10):
        a = i*PI/5+PI/10; x, y = 25+19*math.cos(a), 25+19*math.sin(a); t = a+PI/2
        poly(c, [(x+3*math.cos(t), y+3*math.sin(t)), (25+25*math.cos(a+.06), 25+25*math.sin(a+.06)), (x-3*math.cos(t), y-3*math.sin(t))]); c.set_source(lin(0, 0, 0, 50, BONE)); c.fill_preserve(); c.set_source_rgba(.1, .04, 0, .85); c.set_line_width(.7); c.stroke()
    c.arc(25, 25, 21.6, 0, 7); c.set_source(lin(0, 3, 0, 47, WOOD)); c.fill_preserve(); edge(c); hole(c)
    scene(c, k, CSKY, [(0, (70, 34, 18)), (1, (20, 8, 6))], stakes, disc=lambda y: lin(18, y-8, 32, y+8, [(0, (255, 244, 190)), (1, (255, 130, 40))]), ray=(255, 190, 90))

# ---- castle: royal cloth and polished gold
ROYAL = [(0, (255, 244, 190)), (.3, (236, 190, 84)), (.65, (160, 108, 30)), (1, (84, 52, 14))]
for n, col in enumerate([(38, 74, 168), (150, 30, 48), (90, 44, 140), (24, 110, 92), (60, 70, 92)], 1):
    s, c = base(col, 1, .62, .34)
    for x in range(48, 240, 12):
        for j, y in enumerate((1, 13, 25, 37, 49)):
            X = x+(j % 2)*6; poly(c, [(X, y-3.4), (X+1.9, y), (X, y+3.4), (X-1.9, y)])
    c.set_source_rgba(1, .9, .55, .13); c.fill(); vignette(c, .42); frame(c, ROYAL, 3, 4)
    rrect(c, 5.5, 5.5, W-11, H-11, 3); c.set_source_rgba(1, .86, .45, .45); c.set_line_width(.8); c.stroke()
    for y in (6, H-6):
        poly(c, [(W-6, y-5), (W-1, y), (W-6, y+5), (W-11, y)]); c.set_source(lin(0, y-5, 0, y+5, ROYAL)); c.fill_preserve(); edge(c, .7)
        poly(c, [(W-6, y-2.5), (W-3.5, y), (W-6, y+2.5), (W-8.5, y)]); rgb(c, [min(255, v*1.5+40) for v in col]); c.fill()
    s.write_to_png(f"{OUT}/castle-bg-{n}.png")
def towers(c):
    for x, w, h in ((8, 6, 30), (15, 5, 34), (21, 8, 25), (30, 5, 33), (36, 7, 29)):
        c.rectangle(x, h, w, 50-h)
        if h < 32: poly(c, [(x-1.2, h), (x+w/2, h-7), (x+w+1.2, h)])
        else:
            for d in (0, w-1.5): c.rectangle(x+d, h-1.8, 1.5, 2)
    c.rectangle(0, 38, 50, 12)
def castle_dial(c, k):
    c.arc(25, 25, 24, 0, 7); c.set_source(lin(0, 1, 0, 49, ROYAL)); c.fill_preserve(); edge(c)
    c.arc(25, 25, 21.7, 0, 7); c.set_source_rgba(.3, .16, .02, .55); c.set_line_width(.8); c.stroke(); hole(c)
    scene(c, k, SKY, [(0, (52, 58, 92)), (1, (16, 18, 38))], towers)
    if k in ("night", "dusk"):
        for x, y in ((24.4, 31), (10.4, 35), (39, 34)): c.rectangle(x, y, 1.4, 2.2)
        c.set_source_rgb(1, .84, .4); c.fill()
    for i in range(4):
        a = i*PI/2; x, y = 25+21.8*math.cos(a), 25+21.8*math.sin(a); poly(c, [(x, y-3), (x+3, y), (x, y+3), (x-3, y)]); c.set_source(lin(0, y-3, 0, y+3, [(0, (150, 200, 255)), (1, (30, 70, 190))])); c.fill_preserve(); c.set_source_rgba(.2, .1, 0, .9); c.set_line_width(.7); c.stroke()

# ---- crypt: ice, bones and spirit light
ICE = [(0, (236, 250, 255)), (.3, (140, 190, 220)), (.7, (54, 88, 128)), (1, (18, 32, 58))]
rk = np.random.default_rng(8)
for n, col in enumerate([(40, 76, 118), (72, 52, 118), (34, 104, 92), (58, 70, 86), (86, 40, 90)], 1):
    s, c = base(col, .8, .5, .3)
    for x, y, r in ((90, 48, 46), (170, 52, 52), (225, 44, 34)):
        g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, .45, 1, .85, .30); g.add_color_stop_rgba(1, .45, 1, .85, 0); c.set_source(g); c.paint()
    for _ in range(9):
        x, y = rk.uniform(52, 220), rk.uniform(4, 40); c.move_to(x, y)
        for _ in range(4): x += rk.uniform(-7, 9); y += rk.uniform(2, 7); c.line_to(x, y)
    c.set_source_rgba(.8, .95, 1, .15); c.set_line_width(.8); c.stroke()
    vignette(c, .45); frame(c, ICE, 2.6, 2); x = 50
    while x < W:
        w, h = rk.uniform(3, 6.5), rk.uniform(3, 9) if x > 150 else rk.uniform(2, 5); poly(c, [(x, 2), (x+w, 2), (x+w/2, 2+h)]); c.set_source(lin(0, 2, 0, 11, [(0, (240, 252, 255)), (1, (120, 180, 220, .75))])); c.fill(); x += w+rk.uniform(0, 5)
    s.write_to_png(f"{OUT}/crypt-bg-{n}.png")
KSKY = {"dawn": [(0, (44, 60, 100)), (.6, (150, 140, 180)), (1, (236, 210, 210))], "day": [(0, (90, 130, 160)), (1, (210, 230, 236))],
        "dusk": [(0, (30, 20, 66)), (.6, (110, 60, 130)), (1, (210, 130, 160))], "night": [(0, (6, 10, 30)), (1, (30, 84, 96))]}
def tombs(c):
    for x, w, h in ((10, 6, 33), (32, 7, 31)): c.rectangle(x, h+w/2, w, 20); c.new_sub_path(); c.arc(x+w/2, h+w/2, w/2, PI, 0); c.close_path()
    c.rectangle(22.6, 25, 2.8, 20); c.rectangle(19, 29, 10, 2.8); c.move_to(0, 50); c.line_to(0, 40); c.curve_to(14, 35, 34, 37, 50, 41); c.line_to(50, 50); c.close_path()
def crypt_dial(c, k):
    for i in range(12):
        a = i*PI/6; L = 25 if i % 2 == 0 else 23.4; x, y = 25+18*math.cos(a), 25+18*math.sin(a); t = a+PI/2
        poly(c, [(x+3.4*math.cos(t), y+3.4*math.sin(t)), (25+L*math.cos(a), 25+L*math.sin(a)), (x-3.4*math.cos(t), y-3.4*math.sin(t))]); c.set_source(lin(0, 0, 0, 50, ICE)); c.fill_preserve(); c.set_source_rgba(0, .06, .16, .8); c.set_line_width(.7); c.stroke()
    c.arc(25, 25, 21.4, 0, 7); c.set_source(lin(0, 3, 0, 47, ICE)); c.fill_preserve(); edge(c); hole(c)
    scene(c, k, KSKY, [(0, (30, 46, 66)), (1, (6, 12, 22))], tombs, stars=(170, 255, 230), disc=lambda y: lin(18, y-8, 32, y+8, [(0, (255, 255, 250)), (1, (190, 214, 230))]), ray=(230, 240, 250))

for name, f in (("tavern", tavern_dial), ("elf", elf_dial), ("dwarf", dwarf_dial), ("camp", camp_dial), ("castle", castle_dial), ("crypt", crypt_dial)):
    for k in SKIES: s, c = surf(50, 50); f(c, k); s.write_to_png(f"{OUT}/{name}-dial-{k}.png")

# ---- snow
rng = np.random.default_rng(12); s, c = surf(W, H); c.move_to(0, 0); x = 0; pts = [(0, 6)]
while x < W: x += rng.uniform(9, 20); pts.append((min(x, W), rng.uniform(2.2, 7.5)))
c.line_to(*pts[0])
for (x0, y0), (x1, y1) in zip(pts, pts[1:]): m = (x0+x1)/2; c.curve_to(m, y0, m, y1, x1, y1)
c.line_to(W, 0); c.close_path(); c.set_source(lin(0, 0, 0, 8, [(0, (255, 255, 255)), (1, (188, 212, 242))])); c.fill()
for _ in range(26): c.arc(rng.uniform(52, 226), rng.uniform(9, 40), rng.uniform(.5, 1.1), 0, 7); c.set_source_rgba(1, 1, 1, rng.uniform(.25, .6)); c.fill()
s.write_to_png(f"{OUT}/snow.png")

# ---- plugin icon, and white list icons
if "ART_OUT" in os.environ: raise SystemExit
for px, suf in ((256, ""), (512, "@2x")):
    s, c = surf(50, 50, px/50); rrect(c, 0, 0, 50, 50, 9); c.set_source(lin(0, 0, 0, 50, [(0, (104, 62, 26)), (1, (34, 18, 8))])); c.fill()
    c.save(); c.translate(6.5, 1.5); c.scale(.74, .74); tavern_dial(c, "night"); c.restore()
    for i in range(5):
        x, r = 13+i*6, 2.6 if i == 0 else 2
        c.move_to(x, 44-r); c.line_to(x+r, 44); c.line_to(x, 44+r); c.line_to(x-r, 44); c.close_path()
        rgb(c, (255, 211, 107) if i == 0 else (26, 18, 10)); c.fill_preserve(); rgb(c, (255, 246, 216) if i == 0 else (169, 128, 63)); c.set_line_width(.5); c.stroke()
    s.write_to_png(f"{ROOT}/plugin/icon{suf}.png")
def white(c, k):
    c.scale(k, k); c.set_source_rgb(1, 1, 1); c.set_line_width(1.5); rrect(c, 1, 5, 18, 10, 2); c.stroke()
    c.arc(6, 10, 2.2, 0, 7); c.fill(); c.set_line_width(1.4); c.move_to(10.5, 8.6); c.line_to(16.5, 8.6); c.stroke()
    for x in (11.2, 13.6, 16): c.arc(x, 11.9, .8, 0, 7); c.fill()
for path, size in (("plugin/category", 28), ("action/icon", 20), ("action/key", 72)):
    for m, suf in ((1, ""), (2, "@2x")): s, c = surf(size*m, size*m, 1); white(c, size*m/20); s.write_to_png(f"{ROOT}/{path}{suf}.png")
