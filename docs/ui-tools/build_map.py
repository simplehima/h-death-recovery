"""Port of the "Map v2" design to the TWRP theme.
Run after build_theme.py:  python build_map.py
 - generates new PNG assets into theme/.../portrait_hdeath/images
 - patches portrait_hdeath/ui.xml (fonts, images, variables)
 - replaces <page name="main2"> in common/portrait.xml with the Map v2 home
 - renders previews/map_home_<tab>.png from the same element list (approximation of the GUI engine)
"""
import os, re, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "theme", "bootable", "recovery", "gui", "theme")
THEME = os.path.join(ROOT, "portrait_hdeath")
IMG = os.path.join(THEME, "images")
FONTS = os.path.join(ROOT, "common", "fonts")
PREV = os.path.join(HERE, "..", "previews")
os.makedirs(PREV, exist_ok=True)
sys.argv = [sys.argv[0], IMG]          # gen_assets reads OUT from argv
sys.path.insert(0, HERE)
import gen_assets as G
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 2248
BG = "#0B0D12"; STATUS = "#07080C"; SURF = "#11141C"; NAV = "#0D1017"; LINE = "#222735"
TEXT = "#ECEFF6"; MUTED = "#8D96AA"; ACC = "#8A4BFF"; BRIGHT = "#B48CFF"; OK = "#3DDC97"; DNG = "#FF4D6A"; WARN = "#FFC857"

# ------------------------------------------------------------------ assets
def save(im, name):
    im.save(os.path.join(IMG, name + ".png"))

def solid(w, h, name, color=(0, 0, 0, 0)):
    save(Image.new("RGBA", (w, h), color), name)

def gen_assets():
    line = G.hx("222735")
    for name, h in (("hd_prow", 148), ("hd_row", 140)):
        im = Image.new("RGBA", (W, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rectangle((0, h - 2, W, h), fill=line); save(im, name)
    solid(W, 84, "hd_hit_status"); solid(W, 92, "hd_hit_note"); solid(270, 176, "hd_tab_hit"); solid(96, 96, "hd_hit_96"); solid(96, 96, "hd_hit_slot")
    for n, c in (("ok", "3DDC97"), ("warn", "FFC857"), ("mute", "8D96AA"), ("bad", "FF4D6A")):
        im, d = G.canvas(22, 22); G.rr(d, (0, 0, 22, 22), 5, fill=G.hx(c)); G.done(im, 22, 22, "hd_sq_" + n)
    for ic in ("mount", "install", "backup", "advanced"):
        save(G.icon_img(ic, 58, G.hx("8D96AA"), 7), "hd_tab_%s_off" % ic)
        save(G.icon_img(ic, 58, G.hx("B48CFF"), 7), "hd_tab_%s_on" % ic)
    for ic in ("install", "restore", "backup", "mount", "settings", "advanced", "console", "folder", "file", "lock", "reboot"):
        save(G.icon_img(ic, 52, G.hx("B48CFF"), 7), "hd_ic_" + ic)
    save(G.icon_img("wipe", 52, G.hx("FF4D6A"), 7), "hd_ic_wipe_red")
    save(G.icon_img("reboot", 56, G.hx("ECEFF6"), 7), "hd_pwr")
    save(G.icon_img("chev_r", 40, G.hx("8D96AA"), 8), "hd_chev")
    bi = Image.new("RGBA", (44, 24), (0, 0, 0, 0)); bd = ImageDraw.Draw(bi)
    bd.rounded_rectangle((0, 1, 39, 22), 6, outline=G.hx("8D96AA"), width=3); bd.rectangle((41, 8, 43, 15), fill=G.hx("8D96AA")); bd.rounded_rectangle((6, 7, 33, 16), 2, fill=G.hx("8D96AA"))
    save(bi, "hd_batt")
    # slot toggle (192x96): selected half is accent, flat, 16px corners, hairline outline
    f = G.font(36)
    for sel in ("a", "b"):
        im, d = G.canvas(192, 96)
        G.rr(d, (0, 0, 192, 96), 16, fill=G.hx("0B0D12"), outline=G.hx("222735"), width=2)
        x0 = 0 if sel == "a" else 96
        d.rounded_rectangle(((x0 + 2) * G.SS, 2 * G.SS, (x0 + 94) * G.SS, 94 * G.SS), radius=14 * G.SS, fill=G.hx("8A4BFF"))
        im = im.resize((192, 96), Image.LANCZOS); dd = ImageDraw.Draw(im)
        ft = ImageFont.truetype(os.path.join(FONTS, "Orbitron.ttf"), 34)
        for i, L in enumerate("AB"):
            col = (255, 255, 255, 255) if "ab"[i] == sel else G.hx("8D96AA")
            tw = dd.textlength(L, font=ft); dd.text((i * 96 + 48 - tw / 2, 24), L, font=ft, fill=col)
        save(im, "hd_slot_" + sel)
    # action buttons 300x104
    for n, fill, out in (("pri", "8A4BFF", "8A4BFF"), ("out", None, "222735"), ("dng", None, "7A2F3C")):
        im, d = G.canvas(300, 104)
        G.rr(d, (0, 0, 300, 104), 14, fill=G.hx(fill) if fill else None, outline=G.hx(out), width=2)
        G.done(im, 300, 104, "hd_act_" + n)
    # extended FAB 300x140: icon + "Install"
    im, d = G.canvas(300, 140)
    G.rr(d, (0, 0, 300, 140), 30, fill=G.hx("8A4BFF"))
    G.draw_icon("install", G.Ico(d, 40, 38, 62, G.hx("FFFFFF"), 8))
    im = G.done(im, 300, 140, "hd_fab")
    ft = ImageFont.truetype(os.path.join(FONTS, "Rajdhani-SemiBold.ttf"), 50)
    dd = ImageDraw.Draw(im); dd.text((124, 40), "Install", font=ft, fill=(255, 255, 255, 255)); save(im, "hd_fab")
    # brand mark (hexagon + H), 96px
    im, d = G.canvas(96, 96)
    I = G.Ico(d, 0, 0, 96, G.hx("B48CFF"), 5)
    I.line([(50, 6), (88, 28), (88, 72), (50, 94), (12, 72), (12, 28)], close=True)
    I2 = G.Ico(d, 0, 0, 96, G.hx("FFFFFF"), 5)
    I2.line([(34, 30), (34, 70)]); I2.line([(66, 30), (66, 70)]); I2.line([(34, 50), (66, 50)])
    G.done(im, 96, 96, "hd_mark")

# ------------------------------------------------------------------ element list (emits XML + preview)
EL = []
def el(kind, **k): EL.append((kind, k))

def cond_xml(c):
    return "".join('<condition var1="%s" var2="%s"/>' % (a, b) for a, b in (c or []))

def fill(x, y, w, h, color, c=None): el("fill", x=x, y=y, w=w, h=h, color=color, c=c)
def img(x, y, res, c=None): el("img", x=x, y=y, res=res, c=c)
def txt(x, y, text, font, color, place=None, c=None): el("txt", x=x, y=y, text=text, font=font, color=color, place=place, c=c)
def btn(x, y, res, actions, c=None, hl=True): el("btn", x=x, y=y, res=res, actions=actions, c=c, hl=hl)
def A(fn, arg=""): return (fn, arg)

def to_xml():
    out = []
    for kind, k in EL:
        c = cond_xml(k.get("c"))
        if kind == "fill":
            out.append('<fill color="%s">%s<placement x="%d" y="%d" w="%d" h="%d"/></fill>' % (k["color"], c, k["x"], k["y"], k["w"], k["h"]))
        elif kind == "img":
            out.append('<image>%s<image resource="%s"/><placement x="%d" y="%d"/></image>' % (c, k["res"], k["x"], k["y"]))
        elif kind == "txt":
            pl = ' placement="%s"' % k["place"] if k["place"] is not None else ""
            out.append('<text color="%s">%s<font resource="%s"/><placement x="%d" y="%d"%s/><text>%s</text></text>' % (k["color"], c, k["font"], k["x"], k["y"], pl, k["text"].replace("&", "&amp;")))
        elif kind == "btn":
            acts = "".join('<action function="%s">%s</action>' % a for a in k["actions"])
            hl = '<highlight color="#FFFFFF1A"/>' if k["hl"] else ""
            out.append('<button>%s%s<placement x="%d" y="%d"/><image resource="%s"/><actions>%s</actions></button>' % (c, hl, k["x"], k["y"], k["res"], acts))
    return "\n\t\t\t".join(out)

# ------------------------------------------------------------------ the page
Y0, RH = 344, 148
PARTS = [  # name, suffix?, desc, state(text, color), fs, actions[(label, kind, actions)]
    ("boot", 1, "kernel", ("kernel", MUTED), "raw"),
    ("vendor_boot", 1, "H-Death Recovery", ("this", BRIGHT), "raw"),
    ("system", 1, "dynamic partition", ("dynamic", MUTED), "erofs"),
    ("vendor", 1, "dynamic partition", ("dynamic", MUTED), "erofs"),
    ("userdata", 0, "FBE + metadata encryption", None, "f2fs"),
    ("metadata", 0, "dm-default-key", ("ok", MUTED), "ext4"),
    ("efs", 0, "sec_efs, IMEI and Wi-Fi", ("protected", BRIGHT), "ext4"),
]
INST_ZIP = [A("queueclear"), A("set", "tw_selectimage=0"), A("page", "install")]
INST_IMG = [A("queueclear"), A("set", "tw_selectimage=1"), A("page", "install")]
PA = {
    0: [("Flash image", "pri", INST_IMG), ("Back up", "out", [A("page", "backup")])],
    1: [("Flash image", "pri", INST_IMG), ("Back up", "out", [A("page", "backup")])],
    2: [("Flash ROM", "pri", INST_ZIP), ("Back up", "out", [A("page", "backup")]), ("Mount", "out", [A("page", "mount")])],
    3: [("Back up", "out", [A("page", "backup")]), ("Mount", "out", [A("page", "mount")])],
    5: [("Mount", "out", [A("page", "mount")])],
    6: [("Back up EFS", "pri", [A("page", "backup")])],
}
ROWS = {  # tab -> [(kind, ...)]
    1: [("row", "backup", "Updates", "H-Death OTA: check, download, flash", [A("page", "hd_ota")]), ("row", "install", "Install zip", "ROM, Magisk, KernelSU", INST_ZIP), ("row", "folder", "Install image", "boot, vendor_boot, vbmeta", INST_IMG), ("row", "console", "ADB sideload", "from a PC over USB", [A("page", "sideload")])],
    2: [("row", "backup", "Create backup", "choose partitions", [A("page", "backup")]), ("row", "restore", "Restore", "pick a saved backup", [A("page", "restore")])],
    3: [("lbl", "TOOLS"), ("row", "console", "Terminal", "root shell", [A("page", "terminalcommand")]), ("row", "folder", "File manager", "", [A("page", "filemanagerlist")]),
        ("row", "mount", "Mount", "system, vendor, data", [A("page", "mount")]), ("row", "settings", "Settings", "haptics, display, time", [A("page", "settings")]),
        ("row", "advanced", "Advanced", "log copy, partitions", [A("page", "advanced")]), ("lbl", "DANGER"), ("row", "wipe_red", "Wipe", "cache, data, internal", [A("page", "wipe")])],
}
def T(n): return [("hd_tab", str(n))]

SHOT = chr(10)+chr(9)*3+'<action><touch key="power+voldown"/><action function="screenshot"/></action>'

def build_page():
    EL.clear()
    fill(0, 0, W, H, BG)
    fill(0, 0, W, 84, STATUS)
    txt(40, 20, "%tw_time%", "font_xs", MUTED)
    img(872, 28, "hd_batt")
    txt(928, 20, "%tw_battery%", "font_xs", MUTED)
    fill(495, 70, 90, 6, LINE)
    btn(0, 0, "hd_hit_status", [A("overlay", "console")], hl=False)
    # app bar
    img(40, 120, "hd_mark")
    txt(160, 112, "H-DEATH", "font_brand", TEXT)
    txt(160, 172, "Recovery 2.4  ·  SM-A556E", "font_xs", MUTED)
    img(744, 120, "hd_slot_a", [("tw_active_slot", "A")]); img(744, 120, "hd_slot_b", [("tw_active_slot", "B")])
    btn(744, 120, "hd_hit_slot", [A("setbootslot", "A")], hl=False); btn(840, 120, "hd_hit_slot", [A("setbootslot", "B")], hl=False)
    btn(952, 120, "hd_pwr", [A("page", "reboot")])
    # note row
    fill(0, 252, W, 2, LINE); fill(0, 254, W, 90, SURF)
    fill(0, 342, W, 2, LINE)
    enc = [("tw_is_encrypted", "1")]; dec = [("tw_is_encrypted", "0")]
    txt(40, 276, "userdata is locked", "font_m", WARN, c=enc)
    txt(1000, 276, "Decrypt", "font_m", BRIGHT, place=1, c=enc); img(1008, 282, "hd_chev", enc)
    btn(0, 252, "hd_hit_note", [A("page", "decrypt")], c=enc, hl=False)
    txt(40, 276, "userdata is decrypted", "font_m", OK, c=dec)
    # --- tab 0: map ---
    for i, (nm, sfx, desc, state, fs) in enumerate(PARTS):
        y = Y0 + i * RH; c0 = T(0)
        sel = [("hd_sel", str(i))]
        fill(0, y, W, RH - 2, SURF, c0 + sel)
        if i == 4:
            img(40, y + 63, "hd_sq_bad", c0 + enc); img(40, y + 63, "hd_sq_ok", c0 + dec)
        else:
            img(40, y + 63, "hd_sq_mute" if i == 0 else ("hd_sq_ok" if i in (2, 3, 5) else "hd_sq_mute"), c0)
        if sfx:
            for s in ("A", "B"):
                txt(92, y + 22, "%s_%s" % (nm, s.lower()), "font_m", TEXT, c=c0 + [("tw_active_slot", s)])
        else:
            txt(92, y + 22, nm, "font_m", TEXT, c=c0)
        txt(92, y + 82, desc, "font_xs", MUTED, c=c0)
        if state:
            txt(1040, y + 22, state[0], "font_m", state[1], place=1, c=c0)
        else:
            txt(1040, y + 22, "locked", "font_m", DNG, place=1, c=c0 + enc); txt(1040, y + 22, "decrypted", "font_m", OK, place=1, c=c0 + dec)
        txt(1040, y + 82, fs, "font_xs", MUTED, place=1, c=c0)
        btn(0, y, "hd_prow", [A("set", "hd_sel=%d" % i)], c=c0)
    # action panel
    py = Y0 + 7 * RH + 24
    fill(0, py, W, 2, LINE, T(0))
    for i, (nm, sfx, *_r) in enumerate(PARTS):
        label = nm + "_%tw_active_slot%" if sfx else nm
        txt(40, py + 26, "ACTIONS", "font_lbl", MUTED, c=T(0) + [("hd_sel", str(i))])
        if sfx:
            for sl in ("A", "B"):
                txt(240, py + 26, "%s_%s" % (nm, sl.lower()), "font_lbl", BRIGHT, c=T(0) + [("hd_sel", str(i)), ("tw_active_slot", sl)])
        else:
            txt(240, py + 26, nm, "font_lbl", BRIGHT, c=T(0) + [("hd_sel", str(i))])
        acts = PA.get(i)
        if i == 4:
            btn(40, py + 90, "hd_act_pri", [A("page", "decrypt")], c=T(0) + [("hd_sel", "4")] + enc)
            txt(190, py + 118, "Decrypt", "font_m", "#FFFFFF", place=5, c=T(0) + [("hd_sel", "4")] + enc)
            btn(40, py + 90, "hd_act_out", [A("page", "filemanagerlist")], c=T(0) + [("hd_sel", "4")] + dec)
            txt(190, py + 118, "Browse files", "font_m", TEXT, place=5, c=T(0) + [("hd_sel", "4")] + dec)
            btn(356, py + 90, "hd_act_out", [A("page", "backup")], c=T(0) + [("hd_sel", "4")])
            txt(506, py + 118, "Back up", "font_m", TEXT, place=5, c=T(0) + [("hd_sel", "4")])
            btn(672, py + 90, "hd_act_dng", [A("page", "wipe")], c=T(0) + [("hd_sel", "4")])
            txt(822, py + 118, "Wipe", "font_m", DNG, place=5, c=T(0) + [("hd_sel", "4")])
            continue
        for j, (lab, kind, ax) in enumerate(acts):
            x = 40 + j * 316; cc = T(0) + [("hd_sel", str(i))]
            btn(x, py + 90, "hd_act_" + kind, ax, c=cc)
            txt(x + 150, py + 118, lab, "font_m", "#FFFFFF" if kind == "pri" else TEXT, place=5, c=cc)
    # --- tabs 1..3 ---
    for t, items in ROWS.items():
        y = Y0
        for it in items:
            if it[0] == "lbl":
                txt(40, y + 22, it[1], "font_lbl", MUTED, c=T(t)); y += 72
            else:
                _, ic, title, sub, ax = it
                img(40, y + 44, "hd_ic_" + ic, T(t))
                txt(132, y + 24 if sub else y + 46, title, "font_m", DNG if "red" in ic else TEXT, c=T(t))
                if sub: txt(132, y + 82, sub, "font_xs", MUTED, c=T(t))
                img(1000, y + 50, "hd_chev", T(t)); btn(0, y, "hd_row", ax, c=T(t)); y += 140
    # --- fab ---
    for t in (0, 1, 2):
        btn(740, 1892, "hd_fab", INST_ZIP, c=T(t), hl=False)
    # --- tab bar ---
    fill(0, 2072, W, 176, NAV); fill(0, 2072, W, 2, LINE)
    names = [("mount", "MAP"), ("install", "FLASH"), ("backup", "BACKUP"), ("advanced", "TOOLS")]
    for i, (ic, lab) in enumerate(names):
        cx = 135 + 270 * i
        fill(270 * i, 2070, 270, 6, ACC, T(i))
        img(cx - 29, 2092, "hd_tab_%s_on" % ic, T(i))
        for j in range(4):
            if j != i: img(cx - 29, 2092, "hd_tab_%s_off" % ic, T(j))
        txt(cx, 2158, lab, "font_xs", BRIGHT, place=5, c=T(i))
        for j in range(4):
            if j != i: txt(cx, 2158, lab, "font_xs", MUTED, place=5, c=T(j))
        btn(270 * i, 2072, "hd_tab_hit", [A("set", "hd_tab=%d" % i)], hl=False)
    return to_xml() + SHOT


def ota_page():
    EL.clear()
    ys = (1640, 1770)
    labs = [("Check", "pri", [A("terminalcommand", "/system/bin/hdeath-ota check")]),
            ("Download", "out", [A("terminalcommand", "/system/bin/hdeath-ota fetch")]),
            ("Flash", "pri", [A("queueclear"), A("set", "tw_filename=/sdcard/H-Death/ota/update.zip"), A("queuezip"), A("page", "flash_confirm")]),
            ("Verify", "out", [A("terminalcommand", "/system/bin/hdeath-ota verify")]),
            ("Status", "out", [A("terminalcommand", "/system/bin/hdeath-ota status")]),
            ("Clean", "dng", [A("terminalcommand", "/system/bin/hdeath-ota clean")])]
    for i, (lab, kind, ax) in enumerate(labs):
        x = 40 + (i % 3) * 316; y = ys[i // 3]
        btn(x, y, "hd_act_" + kind, ax, c=[("tw_busy", "0")])
        txt(x + 150, y + 28, lab, "font_m", "#FFFFFF" if kind == "pri" else (DNG if kind == "dng" else TEXT), place=5)
    body = to_xml() + SHOT
    NL = chr(10) + chr(9) * 3
    head = ('<template name="page"/>' + NL +
            '<text style="text_l"><placement x="%col1_x_header%" y="%row3_header_y%"/><text>Updates</text></text>' + NL +
            '<text color="%accent_bright%"><font resource="font_m"/><placement x="%col1_x_header%" y="%row4_header_y%"/><text>H-Death OTA  |  recovery builds</text></text>' + NL +
            '<template name="console"/>' + NL + '<template name="progress_bar"/>' + NL)
    return '<page name="hd_ota">' + NL + head + body + chr(10) + chr(9) * 2 + "</page>"

# ------------------------------------------------------------------ patch XML
def patch():
    p = os.path.join(THEME, "ui.xml"); s = open(p, encoding="utf-8").read()
    if "font_brand" not in s:
        s = s.replace('<font name="fixed"', '<font name="font_brand" filename="Orbitron.ttf" size="42"/>\n\t\t<font name="font_lbl" filename="Orbitron.ttf" size="28"/>\n\t\t<font name="font_xs" filename="Rajdhani-SemiBold.ttf" size="32"/>\n\t\t<font name="fixed"', 1)
    names = sorted(f[:-4] for f in os.listdir(IMG) if f.startswith("hd_") and f.endswith(".png"))
    TT = chr(9) * 2; NLC = chr(10)
    res = "".join(TT + '<image name="%s" filename="%s"/>' % (n, n) + NLC for n in names if 'name="%s"' % n not in s)
    if res:
        s = s.replace('		<image name="logo"', res + '		<image name="logo"', 1)
    if 'name="hd_tab"' not in s:
        s = s.replace('<variable name="tw_samsung_navbar" value="0" persist="1"/>', '<variable name="tw_samsung_navbar" value="0" persist="1"/>\n\t\t<variable name="hd_tab" value="0"/>\n\t\t<variable name="hd_sel" value="4"/>', 1)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    p = os.path.join(ROOT, "common", "portrait.xml"); s = open(p, encoding="utf-8").read()
    page = '<page name="main2">\n\t\t\t' + build_page() + '\n\t\t</page>'
    s2, n = re.subn(r'<page name="main2">.*?</page>', lambda m: page, s, count=1, flags=re.S)
    assert n == 1
    s2 = re.sub(r'[ \t]*<page name="hd_ota">.*?</page>\n?', '', s2, flags=re.S)
    s2 = s2.replace("</pages>", "\t" + ota_page() + "\n\t</pages>", 1)
    open(p, "w", encoding="utf-8", newline="\n").write(s2)

# ------------------------------------------------------------------ preview renderer
def fnt(name):
    base = {"font_m": ("Rajdhani-SemiBold.ttf", 46), "font_xs": ("Rajdhani-SemiBold.ttf", 32), "font_brand": ("Orbitron.ttf", 42), "font_lbl": ("Orbitron.ttf", 28)}[name]
    return ImageFont.truetype(os.path.join(FONTS, base[0]), base[1])

def holds(c, state):
    for a, b in (c or []):
        if str(state.get(a)) != b: return False
    return True

def render(state, out):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(im)
    for kind, k in EL:
        if not holds(k.get("c"), state): continue
        if kind == "fill": d.rectangle((k["x"], k["y"], k["x"] + k["w"] - 1, k["y"] + k["h"] - 1), fill=k["color"])
        elif kind in ("img", "btn"):
            p = os.path.join(IMG, k["res"] + ".png")
            if os.path.exists(p): t = Image.open(p).convert("RGBA"); im.alpha_composite(t, (k["x"], k["y"]))
        elif kind == "txt":
            f = fnt(k["font"]); text = k["text"].replace("%tw_version%", "3.7.0").replace("%tw_time%", "12:47 PM").replace("%tw_battery%", "86%+").replace("%tw_active_slot%", state["tw_active_slot"])
            w = d.textlength(text, font=f); x = k["x"]
            if k["place"] == 1: x -= w
            elif k["place"] == 5: x -= w / 2
            d.text((x, k["y"]), text, font=f, fill=k["color"])
    im.convert("RGB").save(out)

if __name__ == "__main__":
    gen_assets(); patch(); build_page()
    for t in range(4):
        render({"hd_tab": t, "hd_sel": 4, "tw_is_encrypted": 1, "tw_active_slot": "A"}, os.path.join(PREV, "map_home_%d.png" % t))
    render({"hd_tab": 0, "hd_sel": 2, "tw_is_encrypted": 0, "tw_active_slot": "B"}, os.path.join(PREV, "map_home_dec_b.png"))
    print("ok", len(EL), "elements")
