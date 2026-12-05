"""Extra pieces for the Map theme: baked (perfectly centred) buttons, progress ring frames,
shared template overrides (page header, console, progress) and the slot confirmation pages.
Imported by build_map.py, which calls init() first."""
import os, re, math
from PIL import Image, ImageDraw, ImageFont

G = IMG = FONTS = None
def init(g, img, fonts):
    global G, IMG, FONTS
    G, IMG, FONTS = g, img, fonts

def _font(name, size): return ImageFont.truetype(os.path.join(FONTS, name), size)
def _save(im, name): im.save(os.path.join(IMG, name + ".png"))
def _slug(s): return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")

KIND = {  # fill, outline, text color, icon suffix
    "pri": ("8A4BFF", "8A4BFF", (255, 255, 255, 255), "w"),
    "out": ("141821", "2A3144", (236, 239, 246, 255), "b"),
    "dng": ("1A1218", "7A2F3C", (255, 77, 106, 255), "r"),
}

def bake(label, kind, icon=None, w=300, h=104, size=46, prefix="hd_b_"):
    """Button image with the icon+label group centred exactly. Returns the resource name."""
    name = "%s%s_%s%s" % (prefix, kind, _slug(label), "_" + icon if icon else "")
    fill, out, tc, isuf = KIND[kind]
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=(26 if w < 500 else 30) * S, fill=G.hx(fill), outline=G.hx(out), width=2 * S)
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    f = _font("Rajdhani-SemiBold.ttf", size)
    tw = d.textlength(label, font=f)
    asc, desc = f.getmetrics(); th = asc + desc
    iw, gap = (40, 18) if icon else (0, 0)
    x0 = (w - (iw + gap + tw)) / 2
    if icon:
        ic = G.icon_img(icon, 40, G.hx({"w": "FFFFFF", "b": "B48CFF", "r": "FF4D6A"}[isuf]), 7)
        im.alpha_composite(ic, (int(round(x0)), (h - 40) // 2))
    d.text((x0 + iw + gap, (h - th) / 2 - 1), label, font=f, fill=tc)
    _save(im, name)
    return name

def bake_fab():
    w, h = 300, 140; S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=30 * S, fill=G.hx("8A4BFF"))
    im = im.resize((w, h), Image.LANCZOS); d = ImageDraw.Draw(im)
    f = _font("Rajdhani-SemiBold.ttf", 52); label = "Install"; tw = d.textlength(label, font=f)
    asc, desc = f.getmetrics(); iw, gap = 52, 18
    x0 = (w - (iw + gap + tw)) / 2
    ic = G.icon_img("install", 52, G.hx("FFFFFF"), 7); im.alpha_composite(ic, (int(round(x0)), (h - 52) // 2))
    d.text((x0 + iw + gap, (h - asc - desc) / 2 - 1), label, font=f, fill=(255, 255, 255, 255)); _save(im, "hd_fab")

def bake_nav():
    """Bottom bar of every sub page: three 360x176 tiles, icon over label, both centred."""
    for key, icon, label in (("back", "back", "BACK"), ("home", "home", "HOME"), ("console", "console", "CONSOLE")):
        im = Image.new("RGBA", (360, 176), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        ic = G.icon_img(icon, 58, G.hx("8D96AA"), 7); im.alpha_composite(ic, (151, 28))
        f = _font("Rajdhani-SemiBold.ttf", 32); tw = d.textlength(label, font=f)
        d.text(((360 - tw) / 2, 100), label, font=f, fill=G.hx("8D96AA")); _save(im, "hd_nv_" + key)
    im = Image.new("RGBA", (176, 200), (0, 0, 0, 0)); _save(im, "hd_hit_back")

HEXP = [(50, 6), (88, 28), (88, 72), (50, 94), (12, 72), (12, 28)]
def _hex_points(size, pad):
    s = (size - 2 * pad) / 100.0
    return [(pad + x * s, pad + y * s) for x, y in HEXP]

def bake_rings(size=520):
    S = 2; pad = 40
    pts = _hex_points(size * S, pad * S); pts.append(pts[0])
    segs = [(pts[i], pts[i + 1], math.dist(pts[i], pts[i + 1])) for i in range(6)]
    total = sum(s[2] for s in segs)
    for k in range(21):
        im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        lw = 14 * S
        d.line(pts, fill=G.hx("262D3E"), width=lw, joint="curve")
        if k:
            want = total * k / 20.0; path = [pts[0]]; acc = 0
            for a, b, L in segs:
                if acc + L <= want: path.append(b); acc += L
                else:
                    t = (want - acc) / L; path.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)); break
            col = G.hx("8A4BFF")   # stays purple at 100%: green is kept for the success page
            d.line(path, fill=col, width=lw, joint="curve")
            for p in (path[0], path[-1]): d.ellipse((p[0] - lw / 2, p[1] - lw / 2, p[0] + lw / 2, p[1] + lw / 2), fill=col)
        _save(im.resize((size, size), Image.LANCZOS), "hd_ring_%02d" % k)

def bake_comet(size=520, frames=24, tail=0.17):
    """Working animation for the flash ring: the splash's white light running round the hex.
    Frames hdcomet001..024 (no hd_ prefix, so they are not registered as single images)."""
    S = 2; pad = 40
    pts = _hex_points(size * S, pad * S); pts.append(pts[0])
    segs = [(pts[i], pts[i + 1], math.dist(pts[i], pts[i + 1])) for i in range(6)]
    total = sum(s[2] for s in segs)
    def at(dist):
        dist %= total
        for a, b, L in segs:
            if dist <= L:
                t = dist / L; return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
            dist -= L
        return pts[0]
    lw = 14 * S; steps = 60
    for f in range(frames):
        im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        head = total * f / frames; L = total * tail
        for j in range(steps):
            a = head - L + L * j / steps; b = head - L + L * (j + 1) / steps
            al = int(255 * ((j + 1) / steps) ** 1.6)
            pa, pb = at(a), at(b)
            d.line([pa, pb], fill=(255, 255, 255, al), width=lw)
            d.ellipse((pb[0] - lw / 2, pb[1] - lw / 2, pb[0] + lw / 2, pb[1] + lw / 2), fill=(255, 255, 255, al))
        im.resize((size, size), Image.LANCZOS).save(os.path.join(IMG, "hdcomet%03d.png" % (f + 1)))

def gen_all():
    bake_fab(); bake_nav(); bake_rings(); bake_comet()
    im, d = G.canvas(1000, 720); G.rr(d, (0, 0, 1000, 720), 30, fill=G.hx("06070B"), outline=G.hx("222735"), width=2); G.done(im, 1000, 720, "hd_con_box2")
    im, d = G.canvas(1000, 1560); G.rr(d, (0, 0, 1000, 1560), 30, fill=G.hx("06070B"), outline=G.hx("222735"), width=2); G.done(im, 1000, 1560, "hd_con_big")
    im, d = G.canvas(1000, 124); G.rr(d, (0, 0, 1000, 124), 30, fill=G.hx("11141C"), outline=G.hx("262D3E"), width=2); G.done(im, 1000, 124, "hd_card_name")
    _save(Image.new("RGBA", (1000, 124), (0, 0, 0, 0)), "hd_hit_name")

# ------------------------------------------------------------------ XML
TT = chr(9) * 3; NL = chr(10)
def _j(*lines): return (NL + TT).join(lines)

TEMPLATE_PAGE = _j(
    '<template name="page">',
    '<background color="%background_color%"/>',
    '<fill color="%status_bg%"><placement x="0" y="0" w="%screen_width%" h="84"/></fill>',
    '<fill color="%surface_color%"><placement x="0" y="84" w="%screen_width%" h="212"/></fill>',
    '<fill color="%line_color%"><placement x="0" y="294" w="%screen_width%" h="2"/></fill>',
    '<text color="%text_muted%"><font resource="font_xs"/><placement x="40" y="20"/><text>%tw_time%</text></text>',
    '<image><image resource="hd_batt"/><placement x="872" y="28"/></image>',
    '<text color="%text_muted%"><font resource="font_xs"/><placement x="928" y="20"/><text>%tw_battery%</text></text>',
    '<image><condition var1="tw_busy" var2="0"/><image resource="hd_back"/><placement x="52" y="164"/></image>',
    '<button><condition var1="tw_busy" var2="0"/><placement x="0" y="96"/><image resource="hd_hit_back"/><action function="key">back</action></button>',
    '<fill color="%nav_bg%"><condition var1="tw_busy" var2="0"/><placement x="0" y="%navbar_y%" w="%screen_width%" h="176"/></fill>',
    '<fill color="%line_color%"><condition var1="tw_busy" var2="0"/><placement x="0" y="%navbar_y%" w="%screen_width%" h="2"/></fill>',
    '<button><condition var1="tw_busy" var2="0"/><highlight color="#FFFFFF1A"/><placement x="0" y="2072"/><image resource="hd_nv_back"/><action function="key">back</action></button>',
    '<button><condition var1="tw_busy" var2="0"/><highlight color="#FFFFFF1A"/><placement x="360" y="2072"/><image resource="hd_nv_home"/><action function="key">home</action></button>',
    '<button><condition var1="tw_busy" var2="0"/><highlight color="#FFFFFF1A"/><placement x="720" y="2072"/><image resource="hd_nv_console"/><action function="overlay">slideout</action></button>',
    '<action><touch key="power"/><action function="togglebacklight"/></action>',
    '<action><touch key="power+voldown"/><action function="screenshot"/></action>',
    '</template>')

def _ring_images():
    out = []
    for k in range(21):
        c = '<condition var1="ui_progress" op="&gt;=" var2="%d"/>' % (k * 5)
        if k < 20: c += '<condition var1="ui_progress" op="&lt;" var2="%d"/>' % (k * 5 + 5)
        out.append('<image>%s<image resource="hd_ring_%02d"/><placement x="280" y="330"/></image>' % (c, k))
    return out

TEMPLATE_PROGRESS = _j('<template name="progress_bar">', *(_ring_images() + [
    '<progressbar><placement x="0" y="0"/><resource empty="hd_hit_96" full="hd_hit_96"/><data name="ui_progress"/></progressbar>',
    '<animation><condition var1="tw_operation_state" var2="0"/><placement x="280" y="330"/><resource name="hdcomet"/><speed fps="24" render="1"/><loop frame="1"/></animation>',
    '<text color="%text_color%"><font resource="font_xl"/><placement x="540" y="540" placement="5"/><text>%ui_progress%%</text></text>',
    '<text color="%text_muted%"><condition var1="tw_operation_state" var2="0"/><font resource="font_xs"/><placement x="540" y="1640" placement="5"/><text>Working. Do not reboot until this finishes.</text></text>',
    '</template>']))

TEMPLATE_CONSOLE = _j('<template name="console">',
    '<image><image resource="hd_con_box2"/><placement x="40" y="880"/></image>',
    '<console><placement x="68" y="904" w="944" h="672"/></console>',
    '</template>')

def patch_templates(s):
    for name, new in (("page", TEMPLATE_PAGE), ("progress_bar", TEMPLATE_PROGRESS), ("console", TEMPLATE_CONSOLE)):
        s, n = re.subn(r'<template name="%s">.*?</template>' % name, lambda m: new, s, count=1, flags=re.S)
        assert n == 1, name
    s = s.replace('<font name="font_xl" filename="Orbitron.ttf" size="110"/>', '<font name="font_xl" filename="Orbitron.ttf" size="92"/>')   # "100%" must fit inside the ring
    if 'name="font_xl"' not in s:
        s = s.replace('<font name="fixed"', '<font name="font_xl" filename="Orbitron.ttf" size="92"/>' + NL + chr(9) * 2 + '<font name="fixed"', 1)
    return s

def slot_pages(bg_status):
    """Confirmation pages for switching the boot slot. bg_status is a callable returning status-bar XML."""
    pages = []
    for tgt, other in (("A", "B"), ("B", "A")):
        cancel = bake("Cancel", "out", None, 488, 116, 46, "hd_w_"); sw = bake("Switch to slot " + tgt, "pri", None, 488, 116, 46, "hd_w_")
        body = _j(
            '<page name="hd_slot_TL">',
            '<background color="%background_color%"/>',
            bg_status(),
            '<image><image resource="hd_back"/><placement x="44" y="132"/></image>',
            '<button><placement x="24" y="112"/><image resource="hd_hit_96"/><action function="page">main2</action></button>',
            '<text color="%text_color%"><font resource="font_brand"/><placement x="150" y="118"/><text>@@HDR@@</text></text>',
            '<text color="%text_muted%"><font resource="font_xs"/><placement x="150" y="176"/><text>Slot TG becomes the boot slot</text></text>',
            '<fill color="%line_color%"><placement x="0" y="252" w="%screen_width%" h="2"/></fill>',
            '<image><image resource="hd_cf_warn"/><placement x="390" y="330"/></image>',
            '<text color="%warning%"><font resource="font_m"/><placement x="540" y="700" placement="5"/><text>This changes what the phone boots next</text></text>',
            '<text color="%text_muted%"><font resource="font_xs"/><placement x="540" y="776" placement="5"/><text>If slot TG has no working ROM, the phone will not start.</text></text>',
            '<text color="%text_muted%"><font resource="font_xs"/><placement x="540" y="822" placement="5"/><text>Flash or restore slot TG first.</text></text>',
            '<text color="%text_muted%"><font resource="font_xs"/><placement x="540" y="898" placement="5"/><text>Slot OT stays untouched and you can switch back.</text></text>',
            '<button><placement x="40" y="1700"/><image resource="CANCEL"/><action function="page">main2</action></button>',
            '<button><placement x="552" y="1700"/><image resource="SWITCH"/><actions><action function="setbootslot">TG</action><action function="page">main2</action></actions></button>',
            '</page>')
        body = body.replace("TL", tgt.lower()).replace("TG", tgt).replace("OT", other).replace("CANCEL", cancel).replace("SWITCH", sw)
        body = body.replace("@@HDR@@", "SWITCH SLOT")   # last: the title holds the SWITCH and OT tokens
        pages.append(body)
    return (NL + chr(9) * 2).join(pages)
