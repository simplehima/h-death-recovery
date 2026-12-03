"""Generate all PNG assets for the H-Death TWRP theme (1080x2248 usable area).
Run: python -I gen_assets.py <out_images_dir>
"""
import math, os, shutil, sys
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "theme", "images")
os.makedirs(OUT, exist_ok=True)
SS = 4  # supersample

def hx(s, a=255):
    s = s.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)

BG = hx("0A0C11"); SURF = hx("141821"); SURF2 = hx("1B2030"); LINE = hx("262D3E")
TEXT = hx("ECEFF6"); MUTED = hx("8D96AA")
ACC = hx("8A4BFF"); ACC2 = hx("B48CFF"); ACC_DIM = hx("8A4BFF", 56)
OK = hx("3DDC97"); FAIL = hx("FF4D6A"); FAIL_DIM = hx("FF4D6A", 50); WARN = hx("FFC857")
WHITE = (255, 255, 255, 255)

def canvas(w, h):
    im = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)

def done(im, w, h, name):
    im = im.resize((w, h), Image.LANCZOS)
    im.save(os.path.join(OUT, name + ".png"))
    return im

def rr(d, box, r, fill=None, outline=None, width=0):
    x0, y0, x1, y1 = [v * SS for v in box]
    d.rounded_rectangle((x0, y0, x1 - 1, y1 - 1), radius=r * SS, fill=fill, outline=outline, width=width * SS)

# ---------- vector icon helper (100x100 grid) ----------
class Ico:
    def __init__(self, d, ox, oy, size, color, sw=8):
        self.d, self.ox, self.oy, self.s, self.c, self.sw = d, ox, oy, size / 100.0, color, sw

    def p(self, x, y):
        return ((self.ox + x * self.s) * SS, (self.oy + y * self.s) * SS)

    def w(self):
        return max(1, int(self.sw * self.s * SS))

    def line(self, pts, close=False):
        P = [self.p(*q) for q in pts] + ([self.p(*pts[0])] if close else [])
        w = self.w()
        self.d.line(P, fill=self.c, width=w, joint="curve")
        for q in P:
            self.d.ellipse((q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2), fill=self.c)

    def circle(self, cx, cy, r, fill=False):
        a = self.p(cx - r, cy - r); b = self.p(cx + r, cy + r)
        if fill:
            self.d.ellipse((*a, *b), fill=self.c)
        else:
            self.d.ellipse((*a, *b), outline=self.c, width=self.w())

    def arc(self, cx, cy, r, s, e):
        a = self.p(cx - r, cy - r); b = self.p(cx + r, cy + r)
        self.d.arc((*a, *b), s, e, fill=self.c, width=self.w())
        for ang in (s, e):
            q = self.p(cx + r * math.cos(math.radians(ang)), cy + r * math.sin(math.radians(ang)))
            w = self.w()
            self.d.ellipse((q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2), fill=self.c)

    def poly(self, pts):
        self.d.polygon([self.p(*q) for q in pts], fill=self.c)

    def rect(self, x0, y0, x1, y1, r=8, fill=False):
        a = self.p(x0, y0); b = self.p(x1, y1)
        if fill:
            self.d.rounded_rectangle((*a, *b), radius=r * self.s * SS, fill=self.c)
        else:
            self.d.rounded_rectangle((*a, *b), radius=r * self.s * SS, outline=self.c, width=self.w())

def draw_icon(name, ico):
    I = ico
    if name == "install":
        I.line([(18, 62), (18, 82), (82, 82), (82, 62)]); I.line([(50, 14), (50, 60)]); I.line([(30, 42), (50, 62), (70, 42)])
    elif name == "wipe":
        I.line([(20, 28), (80, 28)]); I.line([(40, 28), (40, 16), (60, 16), (60, 28)])
        I.line([(28, 28), (33, 84), (67, 84), (72, 28)]); I.line([(45, 44), (45, 70)]); I.line([(57, 44), (57, 70)])
    elif name == "backup":
        I.rect(14, 56, 86, 86, 10); I.circle(70, 71, 4, True); I.line([(50, 46), (50, 12)]); I.line([(32, 30), (50, 12), (68, 30)])
    elif name == "restore":
        I.arc(50, 52, 32, 125, 400); I.poly([(10, 44), (36, 40), (22, 66)]); I.line([(50, 34), (50, 54), (64, 62)])
    elif name == "mount":
        I.rect(12, 32, 88, 72, 12); I.circle(30, 52, 5, True); I.line([(46, 52), (74, 52)]); I.line([(30, 82), (70, 82)])
    elif name == "settings":
        I.circle(50, 50, 14)
        I.arc(50, 50, 30, 0, 359)
        for k in range(8):
            a = math.radians(k * 45)
            I.line([(50 + 30 * math.cos(a), 50 + 30 * math.sin(a)), (50 + 42 * math.cos(a), 50 + 42 * math.sin(a))])
    elif name == "advanced":
        for y, x in ((26, 34), (50, 68), (74, 44)):
            I.line([(14, y), (86, y)]); I.circle(x, y, 10, True)
    elif name == "reboot":
        I.arc(50, 54, 30, -50, 230); I.line([(50, 12), (50, 52)])
    elif name == "back":
        I.line([(62, 22), (34, 50), (62, 78)])
    elif name == "home":
        I.line([(14, 50), (50, 16), (86, 50)]); I.line([(26, 44), (26, 84), (74, 84), (74, 44)]); I.line([(42, 84), (42, 62), (58, 62), (58, 84)])
    elif name == "console":
        I.rect(10, 20, 90, 80, 12); I.line([(28, 38), (44, 50), (28, 62)]); I.line([(52, 64), (72, 64)])
    elif name == "kb_show":
        I.rect(8, 26, 92, 74, 10)
        for x in (24, 40, 56, 72):
            I.circle(x, 42, 2.5, True)
        I.line([(30, 60), (70, 60)])
    elif name == "kb_hide":
        I.rect(8, 22, 92, 66, 10)
        for x in (24, 40, 56, 72):
            I.circle(x, 38, 2.5, True)
        I.line([(34, 80), (50, 92), (66, 80)])
    elif name == "clock":
        I.circle(50, 50, 34); I.line([(50, 28), (50, 52), (66, 62)])
    elif name == "sun":
        I.circle(50, 50, 16)
        for k in range(8):
            a = math.radians(k * 45)
            I.line([(50 + 28 * math.cos(a), 50 + 28 * math.sin(a)), (50 + 40 * math.cos(a), 50 + 40 * math.sin(a))])
    elif name == "vibrate":
        I.rect(34, 16, 66, 84, 8); I.line([(18, 36), (18, 64)]); I.line([(8, 44), (8, 56)]); I.line([(82, 36), (82, 64)]); I.line([(92, 44), (92, 56)])
    elif name == "globe":
        I.circle(50, 50, 36); I.arc(50, 50, 16, 0, 359); I.line([(14, 50), (86, 50)])
    elif name == "folder":
        I.line([(12, 30), (12, 80), (88, 80), (88, 36), (46, 36), (38, 24), (12, 24), (12, 30)])
    elif name == "file":
        I.line([(24, 14), (24, 86), (76, 86), (76, 36), (54, 14), (24, 14)]); I.line([(54, 14), (54, 36), (76, 36)])
    elif name == "lock":
        I.rect(20, 44, 80, 90, 10); I.arc(50, 44, 18, 180, 360); I.line([(32, 44), (32, 38)]); I.line([(68, 44), (68, 38)]); I.circle(50, 66, 5, True)
    elif name == "folder_open":
        I.line([(12, 30), (12, 80), (88, 80), (88, 36), (46, 36), (38, 24), (12, 24), (12, 30)])
    elif name == "backspace":
        I.line([(34, 22), (86, 22), (86, 78), (34, 78), (10, 50), (34, 22)]); I.line([(48, 38), (68, 62)]); I.line([(68, 38), (48, 62)])
    elif name == "enter":
        I.line([(82, 24), (82, 54), (22, 54)]); I.line([(40, 36), (22, 54), (40, 72)])
    elif name == "shift":
        I.line([(50, 84), (50, 36)]); I.line([(26, 56), (50, 28), (74, 56)])
    elif name == "arrow_l":
        I.line([(80, 50), (20, 50)]); I.line([(40, 30), (20, 50), (40, 70)])
    elif name == "arrow_r":
        I.line([(20, 50), (80, 50)]); I.line([(60, 30), (80, 50), (60, 70)])
    elif name == "arrow_u":
        I.line([(50, 80), (50, 20)]); I.line([(30, 40), (50, 20), (70, 40)])
    elif name == "arrow_d":
        I.line([(50, 20), (50, 80)]); I.line([(30, 60), (50, 80), (70, 60)])
    elif name == "chev_r":
        I.line([(38, 22), (66, 50), (38, 78)])

def icon_img(name, px, color, sw=8):
    """standalone icon, px square"""
    im, d = canvas(px, px)
    draw_icon(name, Ico(d, 0, 0, px, color, sw))
    return im.resize((px, px), Image.LANCZOS)

def glyph(name, w, h, size, color, sw=8, ox=None, oy=None, out=None):
    im, d = canvas(w, h)
    ox = (w - size) / 2 if ox is None else ox
    oy = (h - size) / 2 if oy is None else oy
    draw_icon(name, Ico(d, ox, oy, size, color, sw))
    done(im, w, h, out or name)

def font(size):
    return ImageFont.truetype(os.path.join(HERE, "RobotoCondensed-Regular.ttf"), size)

# ============ layout constants (k = 37/32 of the stock 1080x1920 grid) ============
CARD_W, CARD_H, INSET = 504, 330, 12

# ---------- cards ----------
def card_base(w, h, fill=SURF, border=LINE, r=26):
    im, d = canvas(w, h)
    rr(d, (INSET, INSET, w - INSET, h - INSET), r, fill=fill, outline=border, width=2)
    return im, d

def card_icon_tile(im, d, name, tint, fg, tile_fill):
    ox, oy, t = INSET + 28, INSET + 28, 104
    rr(d, (ox, oy, ox + t, oy + t), 28, fill=tile_fill)
    draw_icon(name, Ico(d, ox + 24, oy + 24, 56, fg, 8))

def gen_cards():
    im, d = card_base(CARD_W, 333); done(im, CARD_W, 333, "main_button")
    im, d = card_base(CARD_W, 222, SURF); done(im, CARD_W, 222, "main_button_half_height")
    im, d = card_base(1008 + 0, 222, SURF); done(im, 1008, 222, "main_button_half_height_full_width")
    for name, key, fg, tile, fill, border in [
        ("install", "card_install", WHITE, hx("A47AFF"), ACC, hx("A878FF")),
        ("backup", "card_backup", ACC2, hx("261A4B"), SURF, LINE),
        ("restore", "card_restore", ACC2, hx("261A4B"), SURF, LINE),
        ("mount", "card_mount", ACC2, hx("261A4B"), SURF, LINE),
        ("settings", "card_settings", ACC2, hx("261A4B"), SURF, LINE),
        ("advanced", "card_advanced", ACC2, hx("261A4B"), SURF, LINE),
        ("reboot", "card_reboot", ACC2, hx("261A4B"), SURF, LINE),
        ("wipe", "card_wipe", FAIL, hx("3F1C28"), SURF, hx("5A2634")),
    ]:
        im, d = card_base(CARD_W, CARD_H, fill, border)
        card_icon_tile(im, d, name, None, fg, tile)
        done(im, CARD_W, CARD_H, key)
    # info card
    im, d = card_base(1008, 384, SURF, LINE)
    done(im, 1008, 384, "info_card")

# ---------- buttons / tabs ----------
def pill(w, h, name, fill=SURF2, border=LINE, r=30, inset=8):
    im, d = canvas(w, h)
    rr(d, (inset, inset, w - inset, h - inset), r, fill=fill, outline=border, width=2)
    return im, d

def gen_tabs():
    for n, w in (("tab_3", 312), ("tab_4", 225)):
        im, d = pill(w, 148, n); done(im, w, 148, n)
    # nav icons: 265x148
    for n in ("back", "console", "kb_hide", "kb_show"):
        glyph(n, 265, 148, 64, TEXT, 7)
    # home = accent pill + glyph
    im, d = canvas(265, 148)
    rr(d, (63, 28, 202, 120), 46, fill=ACC)
    draw_icon("home", Ico(d, 102, 40, 62, WHITE, 7))
    done(im, 265, 148, "home")
    # settings tab icons 216x111
    for n, g in (("tab_general", "settings"), ("tab_timezone", "clock"), ("tab_display", "sun"), ("tab_vibration", "vibrate"), ("tab_language", "globe")):
        glyph(g, 216, 111, 58, TEXT, 7, out=n)
    # sort buttons
    for n, kind in (("sort_asc", "u"), ("sort_desc", "d"), ("sort_empty", "e")):
        im, d = pill(312, 148, n)
        cx, cy = 312 - 52, 74
        col = ACC2 if kind != "e" else hx("5A6378")
        if kind == "u":
            d.polygon([((cx - 12) * SS, (cy + 6) * SS), ((cx + 12) * SS, (cy + 6) * SS), (cx * SS, (cy - 12) * SS)], fill=col)
        elif kind == "d":
            d.polygon([((cx - 12) * SS, (cy - 6) * SS), ((cx + 12) * SS, (cy - 6) * SS), (cx * SS, (cy + 12) * SS)], fill=col)
        else:
            d.polygon([((cx - 10) * SS, (cy - 4) * SS), ((cx + 10) * SS, (cy - 4) * SS), (cx * SS, (cy - 16) * SS)], fill=col)
            d.polygon([((cx - 10) * SS, (cy + 4) * SS), ((cx + 10) * SS, (cy + 4) * SS), (cx * SS, (cy + 16) * SS)], fill=col)
        done(im, 312, 148, n)

# ---------- fab, checkbox, radio, file icons ----------
def gen_small():
    im, d = canvas(216, 222)
    rr(d, (28, 28, 188, 194), 40, fill=ACC)
    draw_icon("folder", Ico(d, 78, 79, 60, WHITE, 7))
    done(im, 216, 222, "fab_selectfolder")
    for n, on in (("checkbox_false", False), ("checkbox_true", True)):
        im, d = canvas(72, 111)
        rr(d, (14, 37, 58, 81), 11, fill=ACC if on else None, outline=ACC if on else hx("5A6378"), width=3)
        if on:
            Ico(d, 14, 37, 44, WHITE, 11).line([(22, 52), (42, 72), (78, 30)])
        done(im, 72, 111, n)
    for n, on in (("radio_false", False), ("radio_true", True)):
        im, d = canvas(72, 111)
        d.ellipse((14 * SS, 37 * SS, 58 * SS, 81 * SS), outline=ACC if on else hx("5A6378"), width=3 * SS)
        if on:
            d.ellipse((24 * SS, 47 * SS, 48 * SS, 71 * SS), fill=ACC)
        done(im, 72, 111, n)
    glyph("file", 72, 111, 44, MUTED, 8, out="file")
    glyph("folder", 72, 111, 46, ACC2, 8, out="folder")
    im, d = canvas(72, 125)
    rr(d, (22, 30, 50, 95), 14, fill=ACC)
    for y in (50, 62, 74):
        d.line([(30 * SS, y * SS), (42 * SS, y * SS)], fill=WHITE, width=2 * SS)
    done(im, 72, 125, "handle")
    shutil.copy(os.path.join(HERE, "..", "src_orig", "cursor.png"), os.path.join(OUT, "cursor.png"))

# ---------- progress ----------
def gen_progress():
    W, H = 1008, 74
    im, d = canvas(W, H); rr(d, (0, 24, W, 50), 13, fill=SURF2, outline=LINE, width=2); done(im, W, H, "progress_empty")
    im, d = canvas(W, H); rr(d, (0, 24, W, 50), 13, fill=ACC); done(im, W, H, "progress_fill")
    for i in range(12):
        im, d = canvas(W, H)
        rr(d, (0, 24, W, 50), 13, fill=SURF2, outline=LINE, width=2)
        seg = 300
        x = int((W + seg) * i / 12) - seg
        layer = Image.new("RGBA", im.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle((x * SS, 24 * SS, (x + seg) * SS, 49 * SS), radius=13 * SS, fill=ACC)
        mask = Image.new("L", im.size, 0); md = ImageDraw.Draw(mask)
        md.rounded_rectangle((0, 24 * SS, W * SS - 1, 50 * SS - 1), radius=13 * SS, fill=255)
        layer.putalpha(Image.composite(layer.getchannel("A"), Image.new("L", im.size, 0), mask))
        im.alpha_composite(layer)
        done(im, W, H, "indeterminate%03d" % (i + 1))

# ---------- slider (slide to confirm) ----------
def gen_slider():
    W, H = 936, 222
    im, d = canvas(W, H); rr(d, (10, 20, W - 10, H - 20), 91, fill=SURF2, outline=LINE, width=2); done(im, W, H, "slider")
    im, d = canvas(W, H); rr(d, (10, 20, W - 10, H - 20), 91, fill=hx("8A4BFF", 150)); done(im, W, H, "slider_used")
    im, d = canvas(288, H)
    rr(d, (10, 20, 278, H - 20), 91, fill=ACC, outline=hx("B48CFF"), width=2)
    Ico(d, 100, 71, 88, WHITE, 7).line([(26, 28), (54, 50), (26, 72)])
    Ico(d, 100, 71, 88, WHITE, 7).line([(48, 28), (76, 50), (48, 72)])
    done(im, 288, H, "slider_touch")

# ---------- keyboard glyphs ----------
def gen_kb():
    glyph("backspace", 162, 186, 62, TEXT, 7, out="backspace")
    # enter: accent circle-ish key hint
    glyph("enter", 162, 186, 62, ACC2, 8, out="enter")
    glyph("shift", 162, 186, 62, TEXT, 7, out="shift")
    im, d = canvas(162, 186)
    ic = Ico(d, 50, 62, 62, ACC2, 7)
    ic.poly([(50, 24), (78, 58), (62, 58), (62, 80), (38, 80), (38, 58), (22, 58)])
    done(im, 162, 186, "shift_fill")
    im, d = canvas(540, 186)
    d.line([(190 * SS, 108 * SS), (190 * SS, 120 * SS), (350 * SS, 120 * SS), (350 * SS, 108 * SS)], fill=MUTED, width=4 * SS)
    done(im, 540, 186, "space")
    for n, g in (("kb_arrow_left", "arrow_l"), ("kb_arrow_right", "arrow_r"), ("kb_arrow_up", "arrow_u"), ("kb_arrow_down", "arrow_d")):
        glyph(g, 154, 111, 52, TEXT, 7, out=n)

# ---------- logo + splash + lock ----------
def gen_logo():
    W, H = 184, 296
    im, d = canvas(W, H)
    x0, y0, s = 32, 128, 120
    rr(d, (x0, y0, x0 + s, y0 + s), 32, fill=ACC)
    # inner highlight stroke
    rr(d, (x0, y0, x0 + s, y0 + s), 32, outline=hx("B48CFF"), width=2)
    # H mark with a "death" gap in the crossbar
    bw = 15
    d.rounded_rectangle(((x0 + 32) * SS, (y0 + 28) * SS, (x0 + 32 + bw) * SS, (y0 + 92) * SS), radius=4 * SS, fill=WHITE)
    d.rounded_rectangle(((x0 + 88 - bw) * SS, (y0 + 28) * SS, (x0 + 88) * SS, (y0 + 92) * SS), radius=4 * SS, fill=WHITE)
    d.rectangle(((x0 + 32) * SS, (y0 + 54) * SS, (x0 + 52) * SS, (y0 + 66) * SS), fill=WHITE)
    d.rectangle(((x0 + 68) * SS, (y0 + 54) * SS, (x0 + 88) * SS, (y0 + 66) * SS), fill=WHITE)
    d.ellipse(((x0 + 54) * SS, (y0 + 54) * SS, (x0 + 66) * SS, (y0 + 66) * SS), fill=hx("0A0C11"))
    done(im, W, H, "logo")

def gen_misc():
    im, d = canvas(344, 450)
    ic = Ico(d, 62, 80, 220, ACC2, 6)
    draw_icon("lock", ic)
    done(im, 344, 450, "unlock_icon")
    # splash
    im, d = canvas(500, 500)
    d.ellipse((60 * SS, 60 * SS, 440 * SS, 440 * SS), fill=hx("8A4BFF", 30))
    rr(d, (110, 110, 390, 390), 76, fill=ACC, outline=hx("B48CFF"), width=3)
    bw = 34
    d.rounded_rectangle((180 * SS, 175 * SS, (180 + bw) * SS, 325 * SS), radius=8 * SS, fill=WHITE)
    d.rounded_rectangle(((320 - bw) * SS, 175 * SS, 320 * SS, 325 * SS), radius=8 * SS, fill=WHITE)
    d.rectangle((180 * SS, 238 * SS, 232 * SS, 262 * SS), fill=WHITE)
    d.rectangle((268 * SS, 238 * SS, 320 * SS, 262 * SS), fill=WHITE)
    d.ellipse((234 * SS, 238 * SS, 266 * SS, 270 * SS), fill=hx("0A0C11"))
    done(im, 500, 500, "splashlogo")
    # wordmark
    im = Image.new("RGBA", (708, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font(64); t = "H-DEATH RECOVERY"
    tw = d.textlength(t, font=f)
    d.text(((708 - tw) / 2, 12), t, font=f, fill=TEXT)
    im.save(os.path.join(OUT, "splashteamwin.png"))

if __name__ == "__main__":
    gen_cards(); gen_tabs(); gen_small(); gen_progress(); gen_slider(); gen_kb(); gen_logo(); gen_misc()
    print(len(os.listdir(OUT)), "assets ->", os.path.abspath(OUT))
