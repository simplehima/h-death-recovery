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
import hd_extra as X
import stock_extra as S
X.init(G, IMG, FONTS)
S.init(sys.modules[__name__])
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
    solid(W, H, "hd_hit_full"); solid(W, 84, "hd_hit_status"); solid(W, 92, "hd_hit_note"); solid(270, 176, "hd_tab_hit"); solid(96, 96, "hd_hit_96"); solid(96, 96, "hd_hit_slot")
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
    out = ""
    for t in (c or []):
        out += '<condition var1="%s" var2="%s"/>' % (t[0], t[1]) if len(t) == 2 else '<condition var1="%s" op="%s" var2="%s"/>' % (t[0], t[2], t[1])
    return out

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
UPDF = "/sdcard/H-Death/ota/update.json"
NAVY = "#141821"
OPEN_UPD = [("fileexists", UPDF)]
NO_UPD = [("fileexists", UPDF, "!=")]

def gen_assets2():
    for n, fill, out in (("pri", "8A4BFF", "8A4BFF"), ("out", "141821", "2A3144"), ("dng", "1A1218", "7A2F3C")):
        im, d = G.canvas(300, 104); G.rr(d, (0, 0, 300, 104), 26, fill=G.hx(fill), outline=G.hx(out), width=2); G.done(im, 300, 104, "hd_act_" + n)
        im, d = G.canvas(1000, 116); G.rr(d, (0, 0, 1000, 116), 30, fill=G.hx(fill), outline=G.hx(out), width=2); G.done(im, 1000, 116, "hd_wide_" + n)
    for ic in ("install", "backup", "lock", "mount", "folder", "wipe", "restore"):
        for suf, col in (("w", "FFFFFF"), ("b", "B48CFF"), ("r", "FF4D6A")):
            save(G.icon_img(ic, 40, G.hx(col), 7), "hd_ai_%s_%s" % (ic, suf))
    for ic in ("mount", "install", "backup", "advanced", "reboot"):
        save(G.icon_img(ic, 58, G.hx("8D96AA"), 7), "hd_tab_%s_off" % ic)
        save(G.icon_img(ic, 58, G.hx("ECEFF6"), 7), "hd_tab_%s_on" % ic)
    im, d = G.canvas(128, 64); G.rr(d, (0, 0, 128, 64), 32, fill=G.hx("2E1F5C")); G.done(im, 128, 64, "hd_tab_pill")
    solid(216, 176, "hd_tab_hit")
    save(G.icon_img("back", 56, G.hx("ECEFF6"), 8), "hd_back")
    TW, TH = 488, 290
    for key, icon, tint, fg, border in (("system", "home", "261A4B", "B48CFF", "262D3E"), ("recovery", "restore", "261A4B", "B48CFF", "262D3E"),
                                         ("download", "arrow_d", "261A4B", "B48CFF", "262D3E"), ("fastboot", "advanced", "261A4B", "B48CFF", "262D3E"), ("poweroff", "reboot", "3F1C28", "FF4D6A", "5A2634")):
        im, d = G.canvas(TW, TH); G.rr(d, (0, 0, TW, TH), 34, fill=G.hx("11141C"), outline=G.hx(border), width=2)
        G.rr(d, (28, 28, 132, 132), 28, fill=G.hx(tint)); G.draw_icon(icon, G.Ico(d, 52, 52, 56, G.hx(fg), 8)); G.done(im, TW, TH, "hd_rb_" + key)
    # power off is a full-width bar under the 2x2 grid, so the grid stays even
    im, d = G.canvas(1000, 170); G.rr(d, (0, 0, 1000, 170), 34, fill=G.hx("11141C"), outline=G.hx("5A2634"), width=2)
    G.rr(d, (28, 28, 142, 142), 28, fill=G.hx("3F1C28")); G.draw_icon("reboot", G.Ico(d, 57, 57, 56, G.hx("FF4D6A"), 8))
    G.draw_icon("chev_r", G.Ico(d, 920, 61, 48, G.hx("8D96AA"), 8)); G.done(im, 1000, 170, "hd_rb_poweroff_w")
    im, d = G.canvas(1000, 330); G.rr(d, (0, 0, 1000, 330), 34, fill=G.hx("11141C"), outline=G.hx("262D3E"), width=2); G.done(im, 1000, 330, "hd_card_ota")
    im, d = G.canvas(1000, 700); G.rr(d, (0, 0, 1000, 700), 30, fill=G.hx("06070B"), outline=G.hx("222735"), width=2); G.done(im, 1000, 700, "hd_con_box")
    im, d = G.canvas(160, 160)
    I = G.Ico(d, 0, 0, 160, G.hx("B48CFF"), 6); I.line([(50, 6), (88, 28), (88, 72), (50, 94), (12, 72), (12, 28)], close=True)
    I2 = G.Ico(d, 0, 0, 160, G.hx("FFFFFF"), 6); I2.line([(34, 30), (34, 70)]); I2.line([(66, 30), (66, 70)]); I2.line([(34, 50), (66, 50)])
    G.done(im, 160, 160, "hd_mark_big")
    X.gen_all()
    S.gen_assets()

KIND_SUF = {"pri": "w", "out": "b", "dng": "r"}
def abtn(x, y, lab, kind, ax, ic, c=None):
    btn(x, y, X.bake(lab, kind, ic), ax, c=c)

def status_bar():
    fill(0, 0, W, 84, STATUS)
    txt(40, 20, "%tw_time%", "font_xs", MUTED)
    img(872, 28, "hd_batt")
    txt(928, 20, "%tw_battery%", "font_xs", MUTED)
    fill(495, 70, 90, 6, LINE)
    btn(0, 0, "hd_hit_status", [A("overlay", "slideout")], hl=False)

INST_ZIP = [A("queueclear"), A("set", "tw_selectimage=0"), A("page", "install")]
INST_IMG = [A("queueclear"), A("set", "tw_selectimage=1"), A("page", "install")]
PA = {  # part index -> [(label, kind, actions, icon)]
    0: [("Flash image", "pri", INST_IMG, "install"), ("Back up", "out", [A("page", "backup")], "backup")],
    1: [("Flash image", "pri", INST_IMG, "install"), ("Back up", "out", [A("page", "backup")], "backup")],
    2: [("Flash ROM", "pri", INST_ZIP, "install"), ("Back up", "out", [A("page", "backup")], "backup"), ("Mount", "out", [A("page", "mount")], "mount")],
    3: [("Back up", "out", [A("page", "backup")], "backup"), ("Mount", "out", [A("page", "mount")], "mount")],
    5: [("Mount", "out", [A("page", "mount")], "mount")],
    6: [("Back up EFS", "pri", [A("page", "backup")], "backup")],
}
def rb(param, t1, text, slider, done):
    return [A("set", "tw_back=main2"), A("set", "tw_action=reboot"), A("set", "tw_action_param=" + param), A("set", "tw_reboot_param=" + param),
            A("set", "tw_has_action2=0"), A("set", "tw_text1=" + t1), A("set", "tw_text2="), A("set", "tw_action_text1=" + done),
            A("set", "tw_complete_text1=" + done), A("set", "tw_slider_text=" + slider), A("page", "confirm_action")]
REBOOT_TILES = [
    ("system", "System", "Boot Android", rb("system", "Reboot to system?", "", "Swipe to Reboot", "Rebooting...")),
    ("recovery", "Recovery", "Restart this recovery", rb("recovery", "Reboot to recovery?", "", "Swipe to Reboot", "Rebooting...")),
    ("fastboot", "Fastboot", "fastbootd, USB commands", rb("fastboot", "Reboot to fastboot?", "", "Swipe to Reboot", "Rebooting...")),
    ("download", "Download", "Odin mode", rb("download", "Reboot to download mode?", "", "Swipe to Reboot", "Rebooting...")),
    ("poweroff", "Power off", "Shut the phone down", rb("poweroff", "Power off the phone?", "", "Swipe to Power Off", "Turning Off...")),
]
UPD_ROW = ("row", "backup", "Update ready", "Staged by the system updater", [A("page", "hd_ota")])
ROWS = {
    1: [("row", "install", "Install zip", "ROM, Magisk, KernelSU", INST_ZIP), ("row", "folder", "Install image", "boot, vendor_boot, vbmeta", INST_IMG), ("row", "console", "ADB sideload", "from a PC over USB", [A("page", "sideload")])],
    2: [("row", "backup", "Create backup", "choose partitions", [A("page", "backup")]), ("row", "restore", "Restore", "pick a saved backup", [A("page", "restore")])],
    3: [("lbl", "TOOLS"), ("row", "console", "Terminal", "root shell", [A("page", "terminalcommand")]), ("row", "folder", "File manager", "browse and edit files", [A("page", "filemanagerlist")]),
        ("row", "mount", "Mount", "system, vendor, data", [A("page", "mount")]), ("row", "settings", "Settings", "haptics, display, time", [A("page", "settings")]),
        ("row", "advanced", "Advanced", "logs, contexts, sideload", [A("page", "advanced")]),
        ("lbl", "UTILITIES"), ("row", "file", "Copy log", "save the recovery log to /sdcard", [A("page", "copylog")]), ("row", "lock", "Fix contexts", "restore SELinux labels", [A("page", "fixcontexts")]),
        ("row", "console", "Screenshot", "saved to Pictures", [A("screenshot")]), ("row", "restore", "Reload theme", "apply theme changes", [A("reload")]),
        ("lbl", "DANGER"), ("row", "wipe_red", "Wipe", "cache, data, internal", [A("page", "wipe")])],
}
def T(n): return [("hd_tab", str(n))]

def emit_rows(t, items, y, c):
    for it in items:
        if it[0] == "lbl":
            txt(40, y + 22, it[1], "font_lbl", MUTED, c=c); y += 72
        else:
            _, ic, title, sub, ax = it
            img(40, y + 44, "hd_ic_" + ic, c)
            txt(132, y + 24 if sub else y + 46, title, "font_m", DNG if "red" in ic else TEXT, c=c)
            if sub: txt(132, y + 82, sub, "font_xs", MUTED, c=c)
            img(1000, y + 50, "hd_chev", c); btn(0, y, "hd_row", ax, c=c); y += 140
    return y

SHOT = chr(10) + chr(9) * 3 + '<action><touch key="power+voldown"/><action function="screenshot"/></action>'

def build_page():
    EL.clear()
    fill(0, 0, W, H, BG)
    status_bar()
    img(40, 120, "hd_mark")
    txt(160, 112, "H-DEATH", "font_brand", TEXT)
    txt(160, 172, "Recovery 2.5  ·  SM-A556E", "font_xs", MUTED)
    img(840, 120, "hd_slot_a", [("tw_active_slot", "A")]); img(840, 120, "hd_slot_b", [("tw_active_slot", "B")])
    btn(840, 120, "hd_hit_slot", [A("page", "hd_slot_a")], c=[("tw_active_slot", "B")], hl=False); btn(936, 120, "hd_hit_slot", [A("page", "hd_slot_b")], c=[("tw_active_slot", "A")], hl=False)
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
        fill(0, y, W, RH - 2, "#1B1730", c0 + sel)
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
    py = Y0 + 7 * RH + 24
    fill(0, py, W, 2, LINE, T(0))
    for i, (nm, sfx, *_r) in enumerate(PARTS):
        cs = T(0) + [("hd_sel", str(i))]
        txt(40, py + 26, "ACTIONS", "font_lbl", MUTED, c=cs)
        if sfx:
            for sl in ("A", "B"):
                txt(240, py + 26, "%s_%s" % (nm, sl.lower()), "font_lbl", BRIGHT, c=cs + [("tw_active_slot", sl)])
        else:
            txt(240, py + 26, nm, "font_lbl", BRIGHT, c=cs)
        if i == 4:
            abtn(40, py + 90, "Decrypt", "pri", [A("page", "decrypt")], "lock", cs + enc)
            abtn(40, py + 90, "Browse", "out", [A("page", "filemanagerlist")], "folder", cs + dec)
            abtn(356, py + 90, "Back up", "out", [A("page", "backup")], "backup", cs)
            abtn(672, py + 90, "Wipe", "dng", [A("page", "wipe")], "wipe", cs)
            continue
        for j, (lab, kind, ax, ic) in enumerate(PA[i]):
            abtn(40 + j * 316, py + 90, lab, kind, ax, ic, cs)
    # --- tab 1: flash (Updates row only when the system updater staged one) ---
    y1 = emit_rows(1, [UPD_ROW], Y0, T(1) + OPEN_UPD)
    emit_rows(1, ROWS[1], y1, T(1) + OPEN_UPD)
    emit_rows(1, ROWS[1], Y0, T(1) + NO_UPD)
    for t in (2, 3):
        emit_rows(t, ROWS[t], Y0, T(t))
    # --- tab 4: reboot ---
    txt(40, Y0 + 28, "REBOOT TO", "font_lbl", MUTED, c=T(4))
    grid = [t for t in REBOOT_TILES if t[0] != "poweroff"]
    for k, (key, label, sub, ax) in enumerate(grid):
        x = 40 + (k % 2) * 512; y = Y0 + 92 + (k // 2) * 322
        btn(x, y, "hd_rb_" + key, ax, c=T(4))
        txt(x + 30, y + 160, label, "font_m", TEXT, c=T(4))
        txt(x + 30, y + 218, sub, "font_xs", MUTED, c=T(4))
    yp = Y0 + 92 + ((len(grid) + 1) // 2) * 322
    for key, label, sub, ax in REBOOT_TILES:
        if key == "poweroff":
            btn(40, yp, "hd_rb_poweroff_w", ax, c=T(4))
            txt(200, yp + 34, label, "font_m", DNG, c=T(4))
            txt(200, yp + 98, sub, "font_xs", MUTED, c=T(4))
    txt(40, yp + 170 + 32, "Every reboot asks for a swipe to confirm.", "font_xs", MUTED, c=T(4))
    # --- fab ---
    for t in (0, 1, 2):
        btn(740, 1892, "hd_fab", INST_ZIP, c=T(t), hl=False)
    # --- tab bar ---
    fill(0, 2072, W, 176, NAV); fill(0, 2072, W, 2, LINE)
    names = [("mount", "HOME"), ("install", "FLASH"), ("backup", "BACKUP"), ("advanced", "TOOLS"), ("reboot", "REBOOT")]
    for i, (ic, lab) in enumerate(names):
        cx = 108 + 216 * i
        img(cx - 64, 2092, "hd_tab_pill", T(i))
        img(cx - 29, 2095, "hd_tab_%s_on" % ic, T(i))
        for j in range(5):
            if j != i: img(cx - 29, 2095, "hd_tab_%s_off" % ic, T(j))
        txt(cx, 2170, lab, "font_xs", TEXT, place=5, c=T(i))
        for j in range(5):
            if j != i: txt(cx, 2170, lab, "font_xs", MUTED, place=5, c=T(j))
        btn(216 * i, 2072, "hd_tab_hit", [A("set", "hd_tab=%d" % i)], hl=False)
    return to_xml() + SHOT


DISCARD = [A("set", "tw_back=main2"), A("set", "tw_action=terminalcommand"), A("set", "tw_action_param=/system/bin/hdeath-ota clean"),
           A("set", "tw_has_action2=0"), A("set", "hd_cf_dng=1"), A("set", "tw_text1=Discard the staged update?"),
           A("set", "tw_text2=The downloaded files are deleted."), A("set", "tw_action_text1=Discarding update..."),
           A("set", "tw_complete_text1=Update discarded"), A("set", "tw_slider_text=Swipe to Discard"), A("page", "confirm_action")]

def ota_page():
    EL.clear()
    fill(0, 0, W, H, BG)
    status_bar()
    btn(24, 112, "hd_hit_96", [A("page", "main2")])
    img(44, 132, "hd_back")
    txt(150, 118, "UPDATES", "font_brand", TEXT)
    txt(150, 176, "Staged by the system updater", "font_xs", MUTED)
    fill(0, 252, W, 2, LINE)
    img(40, 300, "hd_card_ota")
    img(72, 336, "hd_ic_backup")
    txt(150, 330, "H-Death Recovery update", "font_m", TEXT)
    txt(150, 388, "Checked before anything is flashed", "font_xs", MUTED)
    txt(72, 480, "1  Verify checks the size and sha256", "font_xs", MUTED)
    txt(72, 530, "2  Install writes both vendor_boot slots", "font_xs", MUTED)
    txt(72, 580, "3  Recovery reboots into the new version", "font_xs", MUTED)
    img(40, 660, "hd_con_box")
    ys = (1420, 1556, 1692)
    for (lab, kind, ax), y in zip((("Install update", "pri", [A("queueclear"), A("set", "tw_filename=/sdcard/H-Death/ota/update.zip"), A("queuezip"), A("page", "flash_confirm")]),
                                   ("Verify files", "out", [A("terminalcommand", "/system/bin/hdeath-ota verify")]),
                                   ("Discard update", "dng", DISCARD)), ys):
        btn(40, y, X.bake(lab, kind, None, 1000, 116, 46, "hd_w_"), ax, c=[("tw_busy", "0")])
    body = to_xml()
    NL = chr(10) + chr(9) * 3
    con = ('<console><placement x="64" y="684" w="952" h="650"/></console>' + NL +
           '<action><touch key="back"/><action function="page">main2</action></action>' + NL +
           '<action><action function="terminalcommand">/system/bin/hdeath-ota status</action></action>' + NL)
    # console must sit above the dark box (drawn in body), so split: box first, console after
    idx = body.index("</image>", body.index("hd_con_box")) + len("</image>")
    body = body[:idx] + NL + con + body[idx:]
    return '<page name="hd_ota">' + NL + body + chr(10) + chr(9) * 2 + "</page>"

INTRO_PAGES = (
    '<page name="main">' + chr(10) + chr(9) * 3 + '<action><condition var1="hd_intro_done" var2="0"/><action function="page">hd_intro</action></action>' + chr(10) + chr(9) * 3 +
    '<action><condition var1="hd_intro_done" var2="1"/><condition var1="fileexists" var2="/sdcard/H-Death/ota/update.json" op="!="/><actions><action function="set">tw_clear_destination=main2</action><action function="page">clear_vars</action></actions></action>' + chr(10) + chr(9) * 3 +
    '<action><condition var1="hd_intro_done" var2="1"/><condition var1="fileexists" var2="/sdcard/H-Death/ota/update.json"/><actions><action function="set">tw_clear_destination=hd_ota</action><action function="page">clear_vars</action></actions></action>' + chr(10) + chr(9) * 2 + '</page>' + chr(10) + chr(9) * 2 +
    '<page name="hd_intro">' + chr(10) + chr(9) * 3 + '<background color="#0A0C11"/>' + chr(10) + chr(9) * 3 +
    '<animation><placement x="290" y="850"/><resource name="hdsplash"/><speed fps="20" render="1"/><loop frame="25"/></animation>' + chr(10) + chr(9) * 3 +
    '<text color="#8D96AA"><font resource="font_xs"/><placement x="540" y="2120" placement="5"/><text>Tap to skip</text></text>' + chr(10) + chr(9) * 3 +
    '<button><placement x="0" y="0"/><image resource="hd_hit_full"/><action function="page">main</action></button>' + chr(10) + chr(9) * 3 +
    '<action><actions><action function="set">hd_intro_done=1</action><action function="set">hd_intro_t=0</action><action function="sleep">4800000</action><action function="set">hd_intro_t=1</action></actions></action>' + chr(10) + chr(9) * 3 +
    '<action><condition var1="hd_intro_t" var2="1"/><action function="page">main</action></action>' + chr(10) + chr(9) * 2 + '</page>')

ADV_ROWS = [
    ("lbl", "SYSTEM"),
    ("row", "file", "Copy log", "save the recovery log to /sdcard", [A("page", "copylog")]),
    ("row", "lock", "Fix contexts", "restore SELinux labels on /data", [A("page", "fixcontexts")]),
    ("row", "restore", "Reload theme", "apply theme file changes", [A("reload")]),
    ("lbl", "FILES AND SHELL"),
    ("row", "console", "Terminal", "root shell", [A("page", "terminalcommand")]),
    ("row", "folder", "File manager", "browse, copy, chmod", [A("page", "filemanagerlist")]),
    ("row", "console", "ADB sideload", "install a zip from a PC", [A("page", "sideload")]),
]

PAGE_KEYS = chr(10) + chr(9) * 3 + '<action><touch key="back"/><action function="page">main2</action></action>' + chr(10) + chr(9) * 3 + '<action><touch key="home"/><action function="page">main</action></action>'

def head_xml(title, sub):
    NL = chr(10) + chr(9) * 3
    return ('<template name="page"/>' + NL +
            '<text style="text_l"><placement x="%col1_x_header%" y="%row3_header_y%"/><text>' + title + '</text></text>' + NL +
            '<text style="text_m"><placement x="%col1_x_header%" y="%row4_header_y%"/><text>' + sub + '</text></text>' + NL)

def adv_page():
    EL.clear()
    emit_rows(9, ADV_ROWS, 320, None)
    return '<page name="advanced">' + chr(10) + chr(9) * 3 + head_xml("Advanced", "Tools for power users") + to_xml() + PAGE_KEYS + chr(10) + chr(9) * 2 + "</page>"

def backup_page():
    EL.clear()
    img(40, 316, "hd_card_name")
    txt(72, 334, "NAME", "font_lbl", MUTED)
    txt(72, 374, "%tw_backup_name%", "font_m", TEXT)
    noadb = [("tw_enable_adb_backup", "1", "!=")]
    btn(40, 316, "hd_hit_name", [A("set", "tw_fileexists=0"), A("page", "backupname1")], c=noadb)
    for i, (lab, ax, c) in enumerate((("Select storage", [A("set", "tw_back=backup"), A("overlay", "select_storage")], noadb),
                                      ("Refresh sizes", [A("refreshsizes"), A("page", "backup")], None),
                                      ("Encrypt", [A("set", "tw_password_not_match=0"), A("page", "backupencryption")], [("tw_include_encrypted_backup", "1"), ("tw_enable_adb_backup", "1", "!=")]))):
        btn(40 + i * 340, 1690, X.bake(lab, "out", None, 320, 104), ax, c=c)
    body = to_xml()
    NL = chr(10) + chr(9) * 3
    multi = ('<action><conditions><condition var1="tw_is_fbe" var2="1"/><condition var1="tw_all_users_decrypted" var2="0"/><condition var1="tw_multiuser_warning_accepted" op="!=" var2="1"/></conditions>'
             '<actions><action function="set">tw_multiuser_warning_destination=backup</action><action function="page">multiuser_warning</action></actions></action>')
    plist = ('<partitionlist><placement x="40" y="470" w="1000" h="1190"/><text>Select partitions to back up</text><data name="tw_backup_list"/><listtype name="backup"/></partitionlist>')
    slider = '<slider><text>{@swipe_backup=Swipe to Backup}</text><action function="page">backup_run</action></slider>'
    return ('<page name="backup">' + NL + multi + NL + head_xml("Backup", "{@storage_hdr=Storage: %tw_storage_display_name% (%tw_storage_free_size% MB)}") +
            body + NL + plist + NL + slider + PAGE_KEYS + chr(10) + chr(9) * 2 + "</page>")

def slideout_page():
    EL.clear()
    fill(0, 0, W, H, BG)
    fill(0, 0, W, 84, STATUS)
    txt(40, 20, "%tw_time%", "font_xs", MUTED)
    img(872, 28, "hd_batt"); txt(928, 20, "%tw_battery%", "font_xs", MUTED)
    img(40, 120, "hd_mark")
    txt(160, 112, "CONSOLE", "font_brand", TEXT)
    txt(160, 172, "Live recovery output", "font_xs", MUTED)
    txt(1040, 120, "Tap here to close", "font_xs", MUTED, place=1)
    btn(0, 0, "hd_hit_status", [A("overlay")], hl=False); btn(0, 84, "hd_hit_note", [A("overlay")], hl=False)
    fill(0, 252, W, 2, LINE)
    img(40, 290, "hd_con_big")
    btn(40, 1900, X.bake("Close", "pri", None, 1000, 116, 46, "hd_w_"), [A("overlay")])
    body = to_xml()
    NL = chr(10) + chr(9) * 3
    idx = body.index("</image>", body.index("hd_con_big")) + len("</image>")
    body = body[:idx] + NL + '<console><placement x="68" y="314" w="944" h="1512"/></console>' + body[idx:]
    return ('<page name="slideout">' + NL + body + NL + '<action><touch key="power"/><action function="togglebacklight"/></action>' + NL +
            '<action><touch key="back"/><action function="overlay"/></action>' + chr(10) + chr(9) * 2 + "</page>")

def fastboot_reboot_page(name="fastbootreboot", back_page="fastboot"):
    """A Reboot menu drawn like the Reboot tab: 2x2 tiles and the power-off bar. Back returns to back_page."""
    EL.clear()
    fb = lambda ax: [A("set", "tw_back=" + name) if a == A("set", "tw_back=main2") else a for a in ax]
    txt(40, Y0 + 28, "REBOOT TO", "font_lbl", MUTED)
    grid = [t for t in REBOOT_TILES if t[0] != "poweroff"]
    for k, (key, label, sub, ax) in enumerate(grid):
        x = 40 + (k % 2) * 512; y = Y0 + 92 + (k // 2) * 322
        btn(x, y, "hd_rb_" + key, fb(ax))
        txt(x + 30, y + 160, label, "font_m", TEXT)
        txt(x + 30, y + 218, sub, "font_xs", MUTED)
    yp = Y0 + 92 + ((len(grid) + 1) // 2) * 322
    for key, label, sub, ax in REBOOT_TILES:
        if key == "poweroff":
            btn(40, yp, "hd_rb_poweroff_w", fb(ax))
            txt(200, yp + 34, label, "font_m", DNG)
            txt(200, yp + 98, sub, "font_xs", MUTED)
    txt(40, yp + 170 + 32, "Every reboot asks for a swipe to confirm.", "font_xs", MUTED)
    NLp = chr(10) + chr(9) * 3
    return ('<page name="' + name + '">' + NLp + '<template name="page"/>' + NLp +
            '<text style="text_l"><placement x="%col1_x_header%" y="%row3_header_y%"/><text>{@reboot_hdr=Reboot}</text></text>' + NLp +
            to_xml() + NLp +
            '<action><touch key="back"/><action function="page">' + back_page + '</action></action>' + NLp +
            '<action><touch key="home"/><action function="page">main</action></action>' + chr(10) + chr(9) * 2 + '</page>')

def swap_page(s, name, new):
    s2, n = re.subn(r'<page name="%s">.*?</page>' % name, lambda m: new, s, count=1, flags=re.S)
    assert n == 1, name
    return s2

UI_FONTS = (('<font name="font_l" filename="RobotoCondensed-Regular.ttf" size="60"/>', '<font name="font_l" filename="Orbitron.ttf" size="48"/>'),
            ('<font name="font_m" filename="RobotoCondensed-Regular.ttf" size="42"/>', '<font name="font_m" filename="Rajdhani-SemiBold.ttf" size="46"/>'),
            ('<font name="font_s" filename="RobotoCondensed-Regular.ttf" size="34"/>', '<font name="font_s" filename="Rajdhani-SemiBold.ttf" size="38"/>'),
            ('<font name="keylabel" filename="RobotoCondensed-Regular.ttf" size="64"/>', '<font name="keylabel" filename="Orbitron.ttf" size="52"/>'),
            ('<font name="keylabel-small" filename="RobotoCondensed-Regular.ttf" size="46"/>', '<font name="keylabel-small" filename="Rajdhani-SemiBold.ttf" size="48"/>'),
            ('<font name="keylabel-longpress" filename="RobotoCondensed-Regular.ttf" size="32"/>', '<font name="keylabel-longpress" filename="Rajdhani-SemiBold.ttf" size="34"/>'))
UI_VARS = (('<variable name="background_color" value="#0A0C11"/>', '<variable name="background_color" value="#0B0D12"/>'),
           ('<placement x="0" y="row1_y" w="%screen_width%" h="tab_height"/>', '<placement x="0" y="%row1_y%" w="%screen_width%" h="%tab_height%"/>'))

def patch_ui_text(s):
    for a, b in UI_FONTS + UI_VARS:
        s = s.replace(a, b)
    if 'name="button_text_color"' not in s:   # used by stock styles but never defined
        s = s.replace('<variable name="accent_bright"', '<variable name="button_text_color" value="#FFFFFF"/>\n\t\t<variable name="fileselector_highlight_font_color" value="#ECEFF6"/>\n\t\t<variable name="accent_bright"', 1)
    return s

def patch_splash():
    p = os.path.join(THEME, "splash.xml"); s = open(p, encoding="utf-8").read()
    s = s.replace('<font name="font_l" filename="RobotoCondensed-Regular.ttf" size="52"/>', '<font name="font_l" filename="Orbitron.ttf" size="40"/>')
    if '<animation name="hdsplash"' not in s:
        s = s.replace('<font name="font_l" filename="Orbitron.ttf" size="40"/>', '<font name="font_l" filename="Orbitron.ttf" size="40"/>\n\t\t<animation name="hdsplash" filename="hdsplash"/>', 1)
    s = s.replace('<placement x="540" y="1320" placement="4"/>', '<placement x="540" y="1420" placement="4"/>').replace('<placement x="540" y="1390" placement="5"/>', '<placement x="540" y="1500" placement="5"/>')
    anim = '<animation><placement x="290" y="850"/><resource name="hdsplash"/><speed fps="20" render="1"/><loop frame="25"/></animation>'
    s = re.sub(r'<animation>.*?</animation>', lambda m: anim, s, flags=re.S)
    s = re.sub(r'<image>\s*<image resource="splashlogo"/>.*?</image>', lambda m: anim, s, flags=re.S)
    open(p, "w", encoding="utf-8", newline="\n").write(s)

def dec_overlay():
    return (chr(10) + chr(9) * 3 + '<!--hd-dec-->' + '<fill color="%surface_color%"><placement x="0" y="84" w="%screen_width%" h="212"/></fill>' + chr(10) + chr(9) * 3 +
            '<fill color="%accent_color%"><placement x="0" y="294" w="%screen_width%" h="4"/></fill>' + chr(10) + chr(9) * 3 +
            '<image><image resource="hd_mark_big"/><placement x="540" y="172" placement="4"/></image>' + chr(10) + chr(9) * 3 +
            '<text color="%text_muted%"><font resource="font_xs"/><placement x="540" y="256" placement="5"/><text>Unlock data</text></text>' + chr(10) + chr(9) * 2)

def patch():
    build_page(); ota_page(); adv_page(); backup_page(); slideout_page()   # bake every button image before images are registered
    EL.clear(); status_bar(); X.slot_pages(lambda: to_xml())
    S.restyle(open(os.path.join(ROOT, "common", "portrait.xml"), encoding="utf-8").read())   # bake its images too
    p = os.path.join(THEME, "ui.xml"); s = open(p, encoding="utf-8").read()
    s = X.patch_templates(s)
    s = patch_ui_text(s)
    if "font_brand" not in s:
        s = s.replace('<font name="fixed"', '<font name="font_brand" filename="Orbitron.ttf" size="42"/>\n\t\t<font name="font_lbl" filename="Orbitron.ttf" size="28"/>\n\t\t<font name="font_xs" filename="Rajdhani-SemiBold.ttf" size="32"/>\n\t\t<font name="fixed"', 1)
    names = sorted(f[:-4] for f in os.listdir(IMG) if f.startswith("hd_") and f.endswith(".png"))
    TT = chr(9) * 2; NLC = chr(10)
    res = "".join(TT + '<image name="%s" filename="%s"/>' % (n, n) + NLC for n in names if 'name="%s"' % n not in s)
    if 'name="hdsplash"' not in s:
        res += TT + '<animation name="hdsplash" filename="hdsplash"/>' + NLC
    if '<animation name="hdcomet"' not in s:   # the template's resource="hdcomet" must not count as registered
        res += TT + '<animation name="hdcomet" filename="hdcomet"/>' + NLC
    if res:
        s = s.replace(TT + '<image name="logo"', res + TT + '<image name="logo"', 1)
    if 'name="hd_tab"' not in s:
        s = s.replace('<variable name="tw_samsung_navbar" value="0" persist="1"/>', '<variable name="tw_samsung_navbar" value="0" persist="1"/>\n\t\t<variable name="hd_tab" value="0"/>\n\t\t<variable name="hd_sel" value="4"/>', 1)
    if 'name="hd_intro_t"' not in s:
        s = s.replace('<variable name="tw_samsung_navbar" value="0" persist="1"/>', '<variable name="tw_samsung_navbar" value="0" persist="1"/>\n\t\t<variable name="hd_intro_t" value="0"/>\n\t\t<variable name="hd_cf_dng" value="0"/>', 1)
    if 'name="hd_intro_done"' not in s:
        s = s.replace('<variable name="hd_tab" value="0"/>', '<variable name="hd_tab" value="0"/>\n\t\t<variable name="hd_intro_done" value="0"/>', 1)
    open(p, "w", encoding="utf-8", newline="\n").write(s)
    p = os.path.join(ROOT, "common", "portrait.xml"); s = S.restyle(open(p, encoding="utf-8").read())
    page = '<page name="main2">\n\t\t\t' + build_page() + '\n\t\t</page>'
    s2, n = re.subn(r'<page name="main2">.*?</page>', lambda m: page, s, count=1, flags=re.S)
    assert n == 1
    s2 = re.sub(r'[ \t]*<page name="hd_ota">.*?</page>\n?', '', s2, flags=re.S)
    s2 = re.sub(r'[ \t]*<page name="hd_intro">.*?</page>\n?', '', s2, flags=re.S)
    s2 = re.sub(r'[ \t]*<page name="hd_slot_[ab]">.*?</page>\n?', '', s2, flags=re.S)
    EL.clear(); status_bar(); stx = to_xml()
    s2 = s2.replace("</pages>", "\t" + ota_page() + "\n\t" + X.slot_pages(lambda: stx) + "\n\t</pages>", 1)
    s2, n = re.subn(r'<page name="main">.*?</page>', lambda m: INTRO_PAGES, s2, count=1, flags=re.S)
    assert n == 1
    s2 = swap_page(s2, "advanced", adv_page())
    s2 = swap_page(s2, "backup", backup_page())
    s2 = swap_page(s2, "slideout", slideout_page())
    s2 = swap_page(s2, "fastbootreboot", fastboot_reboot_page())
    s2 = swap_page(s2, "reboot", fastboot_reboot_page("reboot", "main2"))
    # centred brand mark on the unlock pages
    for pg in ("decrypt", "decrypt_pin", "decrypt_pattern", "trydecrypt"):
        m = re.search(r'<page name="%s">.*?</page>' % pg, s2, flags=re.S)
        if not m or "<!--hd-dec-->" in m.group(0): continue
        blk = m.group(0); new = blk[:-len("</page>")].rstrip() + dec_overlay() + "</page>"
        s2 = s2.replace(blk, new, 1)
    open(p, "w", encoding="utf-8", newline="\n").write(s2)

# ------------------------------------------------------------------ preview renderer
def fnt(name):
    base = {"font_m": ("Rajdhani-SemiBold.ttf", 46), "font_xs": ("Rajdhani-SemiBold.ttf", 32), "font_brand": ("Orbitron.ttf", 42), "font_lbl": ("Orbitron.ttf", 28)}[name]
    return ImageFont.truetype(os.path.join(FONTS, base[0]), base[1])

def holds(c, state):
    for t in (c or []):
        eq = str(state.get(t[0])) == t[1]
        if (len(t) == 3 and eq) or (len(t) == 2 and not eq): return False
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
    gen_assets(); gen_assets2(); patch(); patch_splash(); build_page()
    base = {"hd_sel": 4, "tw_is_encrypted": 1, "tw_active_slot": "A", "fileexists": "none"}
    for t in range(5):
        render(dict(base, hd_tab=t), os.path.join(PREV, "map_home_%d.png" % t))
    render(dict(base, hd_tab=1, fileexists="/sdcard/H-Death/ota/update.json"), os.path.join(PREV, "map_flash_staged.png"))
    render({"hd_tab": 0, "hd_sel": 2, "tw_is_encrypted": 0, "tw_active_slot": "B", "fileexists": "none"}, os.path.join(PREV, "map_home_dec_b.png"))
    ota_page(); render(dict(base, tw_busy=0), os.path.join(PREV, "map_ota.png"))
    print("ok", len(EL), "elements")
