"""Render PNG preview mockups of the theme (approximation of the TWRP GUI engine) using the real generated assets."""
import os, sys
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, "..", "theme", "bootable", "recovery", "gui", "theme", "portrait_hdeath", "images")
OUT = os.path.join(HERE, "..", "previews")
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 2248
def F(s): return ImageFont.truetype(os.path.join(HERE, "RobotoCondensed-Regular.ttf"), s)
def hx(s, a=255):
    s = s.lstrip("#"); return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), a)
BG, SURF, SURF2, LINE = hx("0A0C11"), hx("141821"), hx("1B2030"), hx("262D3E")
TEXT, MUTED, ACC, ACC2 = hx("ECEFF6"), hx("8D96AA"), hx("8A4BFF"), hx("B48CFF")
OK, FAIL = hx("3DDC97"), hx("FF4D6A")
def img(n): return Image.open(os.path.join(IMG, n + ".png")).convert("RGBA")

class Scr:
    def __init__(self):
        self.im = Image.new("RGBA", (W, H), BG); self.d = ImageDraw.Draw(self.im)
    def put(self, n, x, y, center=False):
        i = img(n)
        if center: x -= i.width // 2; y -= i.height // 2
        self.im.alpha_composite(i, (x, y))
    def text(self, x, y, s, size, col=TEXT, anchor="la"):
        self.d.text((x, y), s, font=F(size), fill=col, anchor=anchor)
    def fill(self, x, y, w, h, c): self.d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)

    def chrome(self, title, sub=None, tabs=None, active=0):
        self.fill(0, 0, W, 296, SURF); self.fill(0, 290, W, 6, ACC)
        self.put("logo", 0, 0)
        self.fill(0, 0, W, 84, hx("07080C"))
        self.text(36, 10, "H-Death_1.0", 42, MUTED); self.text(540, 10, "14:07", 42, MUTED, "ma"); self.text(1044, 10, "Battery: 87", 42, MUTED, "ra")
        self.text(184, 104, title, 60)
        if sub: self.text(184, 192, sub, 42, MUTED)
        if tabs:
            self.fill(0, 296, W, 117, SURF)
            tw = W // len(tabs)
            for i, t in enumerate(tabs):
                self.text(i * tw + tw // 2, 330, t, 34, TEXT if i == active else MUTED, "ma")
            self.fill(active * tw, 407, tw, 6, ACC2)
        self.fill(0, 2072, W, 176, hx("0F1219")); self.fill(0, 2072, W, 2, LINE)
        for n, x in (("back", 240), ("home", 540), ("console", 840)):
            self.put(n, x, 2160, True)

def home():
    s = Scr(); s.chrome("H-Death Recovery", "SM-A556E  |  H-Death_1.0")
    items = [("install", "Install"), ("wipe", "Wipe"), ("backup", "Backup"), ("restore", "Restore"), ("mount", "Mount"), ("settings", "Settings"), ("advanced", "Advanced"), ("reboot", "Reboot")]
    for i, (n, l) in enumerate(items):
        x, y = (36, 540)[i % 2], 320 + 330 * (i // 2)
        s.put("card_" + n, x, y); s.text(x + 40, y + 222, l, 60)
    s.put("info_card", 36, 1664)
    for y, a, b, c in ((1716, "Telegram", "@Hima_Simple   @Death_s2", TEXT), (1776, "Support", "t.me/GalaxyA55Global", ACC2), (1876, "Device", "Galaxy A55 (SM-A556E)", TEXT), (1936, "Build", "H-Death_1.0", TEXT)):
        s.text(76, y, a, 34, MUTED); s.text(260, y - 6, b, 42, c)
    s.fill(76, 1846, 928, 2, LINE)
    return s

def listscreen(title, sub, rows, checked=(), kind="folder", tabs=None, active=0, bottom=None):
    s = Scr(); s.chrome(title, sub, tabs, active)
    y = 430 if tabs else 500
    for i, r in enumerate(rows):
        rowh = 120
        if i in checked: s.fill(0, y, W, rowh, hx("8A4BFF", 40))
        icon = {"folder": "folder", "file": "file", "check": "checkbox_true" if i in checked else "checkbox_false", "radio": "radio_true" if i in checked else "radio_false"}[kind if kind != "mixed" else ("folder" if i < 2 else "file")]
        s.put(icon, 40, y + 5)
        s.text(140, y + 34, r, 42, ACC2 if (i in checked) else TEXT)
        s.fill(36, y + rowh - 2, 1008, 2, LINE)
        y += rowh
    return s

def sliderpage(s, label, y=1850):
    s.put("slider", 72, y); s.put("slider_touch", 72, y); s.text(600, y + 74, label, 42, MUTED, "ma")

def install():
    s = listscreen("Install Zip", "Storage: Internal (46211 MB)", ["Android", "Download", "DCIM", "Magisk-v27.zip", "H-Death-ROM.zip", "boot.img", "vbmeta.img"], kind="mixed", tabs=None)
    s.put("tab_3", 36, 320); s.put("tab_3", 384, 320); s.put("tab_3", 732, 320)
    for x, t in ((36, "Name"), (384, "Date"), (732, "Size")): s.text(x + 120, 372, t, 34, TEXT, "ma")
    return s

def wipe():
    s = Scr(); s.chrome("Wipe", "Select what to erase")
    s.put("main_button_half_height_full_width", 36, 330); s.text(540, 405, "Format Data", 42, TEXT, "ma")
    s.put("main_button_half_height_full_width", 36, 570); s.text(540, 645, "Advanced Wipe", 42, TEXT, "ma")
    s.text(76, 840, "Swipe below to factory reset (Data, Cache, Dalvik)", 38, MUTED)
    sliderpage(s, "Swipe to Factory Reset", 1850)
    return s

def pin():
    s = Scr(); s.chrome("Password", "Enter PIN to decrypt Data")
    s.fill(36, 500, 1008, 4, ACC)
    s.text(540, 420, "••••", 90, TEXT, "ma")
    keys = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "", "0", "OK"]
    for i, k in enumerate(keys):
        x, y = 8 + (i % 3) * 354, 1328 + (i // 3) * 186
        s.d.rectangle((x, y, x + 346, y + 178), fill=SURF2 if k else SURF)
        if k: s.text(x + 173, y + 90, k, 64, ACC2 if k == "OK" else TEXT, "mm")
    return s

def reboot():
    s = listscreen("Reboot", None, ["System", "Power Off", "Recovery", "Bootloader", "Download"], kind="folder")
    # list without icons: overwrite icons by background
    for i in range(5): s.fill(30, 330 + i * 120, 100, 110, BG)
    for i, r in enumerate(["System", "Power Off", "Recovery", "Bootloader", "Download"]):
        s.fill(100, 330 + i * 120 + 20, 800, 70, BG); s.text(76, 330 + i * 120 + 34, r, 42)
        s.d.polygon([(990, 330 + i * 120 + 45), (990, 330 + i * 120 + 75), (1010, 330 + i * 120 + 60)], fill=MUTED)
    return s

def flash():
    s = Scr(); s.chrome("Flashing", "H-Death-ROM.zip")
    s.fill(36, 330, 1008, 1100, BG); s.d.rectangle((36, 330, 1043, 1430), outline=LINE, width=2)
    for i, l in enumerate(["Installing zip file '/sdcard/H-Death-ROM.zip'", "Patching system image unconditionally...", "Patching vendor image unconditionally...", "Applying kernel patches...", "Script succeeded: result was [1.000000]", "Updating partition details...", "...done"]):
        s.text(54, 345 + i * 36, l, 30, OK if "succeeded" in l else TEXT)
    s.put("progress_empty", 36, 1700); s.d.rounded_rectangle((36, 1724, 36 + 640, 1750), radius=13, fill=ACC)
    return s

def phone(scr, name):
    full = Image.new("RGBA", (1080, 2340), (0, 0, 0, 255)); full.alpha_composite(scr.im, (0, 92))
    full.convert("RGB").save(os.path.join(OUT, name + ".png"))
    return full

if __name__ == "__main__":
    shots = [("01_home", home()), ("02_install", install()), ("03_wipe", wipe()), ("04_pin_decrypt", pin()), ("05_reboot", reboot()), ("06_flash", flash())]
    fulls = [phone(s, n) for n, s in shots]
    sheet = Image.new("RGB", (3 * 560, 2 * 1180), (24, 24, 28))
    for i, f in enumerate(fulls):
        t = f.convert("RGB").resize((540, 1170), Image.LANCZOS)
        sheet.paste(t, ((i % 3) * 560 + 10, (i // 3) * 1180 + 5))
    sheet.save(os.path.join(OUT, "00_overview.png"))
    print("ok")
