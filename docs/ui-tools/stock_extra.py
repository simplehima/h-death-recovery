"""Restyles the stock TWRP pages that build_map.py does not draw itself: install, wipe, restore,
backup helpers, confirm and result pages, plus the new slider. Works on common/portrait.xml text.
build_map.py calls init(module) once, gen_assets() with the other assets, and restyle(s) on portrait.xml."""
import os, re, html
from PIL import Image, ImageDraw

B = None
def init(m):
    global B
    B = m

def _hx(c, a=255):
    return B.G.hx(c, a) if a != 255 else B.G.hx(c)

def _save(im, name):
    im.save(os.path.join(B.IMG, name + ".png"))

def _gradient(w, h, c0, c1):
    im = Image.new("RGBA", (w, h))
    px = im.load()
    for x in range(w):
        t = x / max(1, w - 1)
        col = tuple(int(c0[i] + (c1[i] - c0[i]) * t) for i in range(3)) + (255,)
        for y in range(h):
            px[x, y] = col
    return im

def _pill_mask(w, h, r, S=4):
    m = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=r * S, fill=255)
    return m.resize((w, h), Image.LANCZOS)

# ------------------------------------------------------------------ assets
def gen_slider():
    G = B.G
    W, H = 1000, 140
    # track: dark pill, hairline outline, faint chevrons that hint at the swipe direction
    im, d = G.canvas(W, H)
    G.rr(d, (0, 0, W, H), 70, fill=_hx("0F121A"), outline=_hx("2A3144"), width=2)
    for i, col in enumerate(("2A3144", "3A4258", "4C5675")):
        ic = G.Ico(d, 790 + i * 44, 26, 88, _hx(col), 7)
        ic.line([(34, 28), (58, 50), (34, 72)])
    G.done(im, W, H, "slider")
    # used part: accent gradient pill, drawn up to the thumb
    g = _gradient(W, H, (70, 36, 170), (138, 75, 255))
    g.putalpha(_pill_mask(W, H, 70))
    _save(g, "slider_used")
    # thumb: a full-height circle so the fill (drawn to the thumb centre by the engine patch) never shows a cut
    TW = 140
    im, d = G.canvas(TW, H)
    d.ellipse((0, 0, TW * G.SS - 1, H * G.SS - 1), fill=_hx("8A4BFF"))
    d.ellipse((5 * G.SS, 5 * G.SS, (TW - 5) * G.SS, (H - 5) * G.SS), fill=_hx("A77BFF"))
    ic = G.Ico(d, 26, 26, 88, _hx("FFFFFF"), 8)
    ic.line([(26, 28), (54, 50), (26, 72)])
    ic.line([(48, 28), (76, 50), (48, 72)])
    G.done(im, TW, H, "slider_touch")
    # red variant for swipes that erase data (registered as hd_ images)
    g = _gradient(W, H, (122, 26, 46), (255, 77, 106))
    g.putalpha(_pill_mask(W, H, 70))
    _save(g, "hd_slider_used_dng")
    im, d = G.canvas(TW, H)
    d.ellipse((0, 0, TW * G.SS - 1, H * G.SS - 1), fill=_hx("FF4D6A"))
    d.ellipse((5 * G.SS, 5 * G.SS, (TW - 5) * G.SS, (H - 5) * G.SS), fill=_hx("FF7A90"))
    ic = G.Ico(d, 26, 26, 88, _hx("FFFFFF"), 8)
    ic.line([(26, 28), (54, 50), (26, 72)])
    ic.line([(48, 28), (76, 50), (48, 72)])
    G.done(im, TW, H, "hd_slider_touch_dng")

def gen_results():
    """Hexagon result badges for the finished pages: green check, red cross (520x520)."""
    G, X = B.G, B.X
    size, S, pad = 520, 2, 40
    pts = X._hex_points(size * S, pad * S); pts.append(pts[0])
    for name, col in (("hd_res_ok", "3DDC97"), ("hd_res_fail", "FF4D6A")):
        im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        lw = 14 * S
        d.line(pts, fill=G.hx(col), width=lw, joint="curve")
        for p in pts[:-1]:
            d.ellipse((p[0] - lw / 2, p[1] - lw / 2, p[0] + lw / 2, p[1] + lw / 2), fill=G.hx(col))
        c = size * S / 2; u = 70 * S; lw2 = 22 * S
        if name == "hd_res_ok":
            gl = [(c - u, c + 0.05 * u), (c - 0.3 * u, c + 0.75 * u), (c + 1.1 * u, c - 0.8 * u)]
        else:
            gl = None
        if gl:
            d.line(gl, fill=G.hx(col), width=lw2, joint="curve")
            for p in (gl[0], gl[-1]):
                d.ellipse((p[0] - lw2 / 2, p[1] - lw2 / 2, p[0] + lw2 / 2, p[1] + lw2 / 2), fill=G.hx(col))
        else:
            for a, b in (((c - u * .8, c - u * .8), (c + u * .8, c + u * .8)), ((c + u * .8, c - u * .8), (c - u * .8, c + u * .8))):
                d.line([a, b], fill=G.hx(col), width=lw2)
                for p in (a, b):
                    d.ellipse((p[0] - lw2 / 2, p[1] - lw2 / 2, p[0] + lw2 / 2, p[1] + lw2 / 2), fill=G.hx(col))
        _save(im.resize((size, size), Image.LANCZOS), name)

def card(w, h, r=28, fill="11141C", out="262D3E"):
    name = "hd_cd_%dx%d_%s" % (w, h, fill)
    G = B.G
    im, d = G.canvas(w, h)
    G.rr(d, (0, 0, w, h), r, fill=_hx(fill), outline=_hx(out), width=2)
    G.done(im, w, h, name)
    return name

def frame(w, h, r=28):
    """Transparent window with an outline; the corners outside the rounded rect are filled with the
    page background, so a square list reads as a rounded card."""
    name = "hd_fr_%dx%d" % (w, h)
    S = 3
    im = Image.new("RGBA", (w * S, h * S), _hx("0B0D12"))
    hole = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(hole).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=r * S, fill=255)
    im.paste((0, 0, 0, 0), (0, 0), hole)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=r * S, outline=_hx("262D3E"), width=2 * S)
    _save(im.resize((w, h), Image.LANCZOS), name)
    return name

CF_BADGES = (("system", "home", "B48CFF"), ("recovery", "restore", "B48CFF"), ("fastboot", "advanced", "B48CFF"),
             ("download", "arrow_d", "B48CFF"), ("poweroff", "reboot", "FF4D6A"))
HEXP = [(50, 6), (88, 28), (88, 72), (50, 94), (12, 72), (12, 28)]

def gen_confirm_badges():
    """Hex badges for the confirm page: one per reboot target, plus an amber '!' for every other action (300x300)."""
    G = B.G
    for key, icon, col in CF_BADGES + (("warn", None, "FFC857"),):
        im, d = G.canvas(300, 300)
        G.Ico(d, 10, 10, 280, G.hx(col), 3.2).line(HEXP, close=True)
        ico = G.Ico(d, 90, 90, 120, G.hx(col), 8)
        if icon:
            G.draw_icon(icon, ico)
        else:
            ico.sw = 9; ico.line([(50, 16), (50, 60)]); ico.circle(50, 82, 6, fill=True)
        G.done(im, 300, 300, "hd_cf_" + key)

def gen_assets():
    gen_slider()
    gen_results()
    gen_confirm_badges()

# ------------------------------------------------------------------ helpers
_VARS = None
def _vars():
    global _VARS
    if _VARS is None:
        t = open(os.path.join(B.THEME, "ui.xml"), encoding="utf-8").read()
        _VARS = dict(re.findall(r'<variable name="([^"]+)" value="([^"]*)"', t))
    return _VARS

def num(tok):
    tok = tok.strip()
    if re.fullmatch(r"-?\d+", tok):
        return int(tok)
    m = re.fullmatch(r"%([a-z0-9_]+)%", tok)
    if m and m.group(1) in _vars() and re.fullmatch(r"-?\d+", _vars()[m.group(1)]):
        return int(_vars()[m.group(1)])
    return None

def _default_text(t):
    m = re.fullmatch(r"\{@[^=}]+=(.*)\}", t.strip(), flags=re.S)
    t = m.group(1) if m else t
    return html.unescape(t).strip()

WARN_BTN = ("Format Data", "Delete", "Wipe Encryption", "Clear")   # cache/Dalvik wipes are routine, not red
def _kind(label):
    if any(k in label for k in WARN_BTN):
        return "dng"
    if label in ("Reboot System", "Reboot"):
        return "pri"
    return "out"

def restyle_buttons(s):
    X = B.X
    def one(m):
        style, body = m.group(1), m.group(2)
        i = body.find("<placement")
        if i < 0:
            return m.group(0)
        pm = re.search(r'<placement x="([^"]+)" y="([^"]+)"\s*/>', body)
        tm = re.search(r"<text>(.*?)</text>", body, flags=re.S)
        if not pm or not tm or "<condition" in body[i:]:
            return m.group(0)
        label = _default_text(tm.group(1))
        if "%" in label or not label:
            return m.group(0)
        x, y = num(pm.group(1)), num(pm.group(2))
        if x is None or y is None:
            return m.group(0)
        if style == "main_button_half_height_full_width":
            w, nx = 1008, 36
        else:
            w = 488
            nx = 36 if x < 300 else 556
        ny = y + (59 if style != "main_button" else 114)
        res = X.bake(label, _kind(label), None, w, 104, 44, "hd_g_")
        conds = body[:i]
        rest = body[tm.end():]
        return ('<button>%s<highlight color="#FFFFFF1A"/><placement x="%d" y="%d"/><image resource="%s"/>%s</button>'
                % (conds, nx, ny, res, rest))
    return re.sub(r'<button style="(main_button_half_height_full_width|main_button_half_height|main_button)">(.*?)</button>', one, s, flags=re.S)

def add_frames(s):
    def one(m):
        tag, body = m.group(1), m.group(2)
        pm = re.search(r'<placement x="([^"]+)" y="([^"]+)" w="([^"]+)" h="([^"]+)"', body)
        if not pm:
            return m.group(0)
        x, y, w, h = [num(pm.group(i)) for i in (1, 2, 3, 4)]
        if None in (x, y, w, h) or w < 400 or h < 200:
            return m.group(0)
        i = body.find("<placement")
        conds = body[:i]
        name = frame(w, h)
        if m.string[m.end():m.end() + 80].lstrip().startswith('<image>') and "hd_fr_" in m.string[m.end():m.end() + 120]:
            return m.group(0)   # frame already added on an earlier run
        return m.group(0) + '<image>%s<image resource="%s"/><placement x="%d" y="%d"/></image>' % (conds, name, x, y)
    return re.sub(r"<(fileselector|partitionlist)>(.*?)</\1>", one, s, flags=re.S)

def list_backgrounds(s):
    def one(m):
        blk = m.group(0)
        return blk.replace('background="%background_color%"', 'background="%surface_color%"').replace('<background color="%background_color%"/>', '<background color="%surface_color%"/>')
    return re.sub(r'<style name="(?:fileselector|partitionlist|partitionlist_storage)">.*?</style>', one, s, flags=re.S)

def _page(s, name, fn):
    m = re.search(r'<page name="%s">.*?</page>' % name, s, flags=re.S)
    if not m:
        print("stock_extra: page missing:", name); return s
    new = fn(m.group(0))
    return s.replace(m.group(0), new, 1)

def _xml(build):
    B.EL.clear()
    build()
    return B.to_xml()

NL = chr(10) + chr(9) * 3

def _card_block(x, y, w, h, bar=None, fill="11141C"):
    B.img(x, y, card(w, h, fill=fill))
    if bar:
        B.fill(x + 24, y + 28, 8, h - 56, bar)

# ------------------------------------------------------------------ pages
def wipe_block():
    def build():
        _card_block(36, 330, 1008, 560)
        B.txt(100, 366, "FACTORY RESET", "font_lbl", B.DNG)
        B.txt(100, 420, "Erases apps, settings and cache", "font_m", B.TEXT)
        B.txt(100, 486, "Data, cache and Dalvik are wiped.", "font_xs", B.MUTED)
        B.txt(100, 536, "Internal storage is kept.", "font_xs", B.MUTED, c=[("tw_has_data_media", "1")])
        B.txt(100, 586, "Android Secure is wiped too.", "font_xs", B.MUTED, c=[("tw_has_android_secure", "1"), ("fileexists", "/and-sec")])
        B.txt(100, 636, "SD-EXT is wiped too.", "font_xs", B.MUTED, c=[("tw_has_sdext_partition", "1")])
        B.txt(100, 726, "Most of the time this is the only wipe you need.", "font_xs", B.TEXT)
        B.txt(100, 790, "Advanced wipe lets you pick single partitions.", "font_xs", B.MUTED)
        B.txt(100, 840, "Press back to cancel.", "font_xs", B.MUTED)
    return _xml(build)

def confirm_block():
    """Centered hero: a hex badge showing what the swipe will do, then the question. No side accent bar."""
    def build():
        for key, _, _ in CF_BADGES:
            B.img(390, 380, "hd_cf_" + key, c=[("tw_action", "reboot"), ("tw_reboot_param", key)])
        B.img(390, 380, "hd_cf_warn", c=[("tw_action", "reboot", "!=")])
        B.txt(540, 760, "%tw_text1%", "font_m", B.TEXT, place=5)
        B.txt(540, 836, "%tw_text2%", "font_xs", B.WARN, place=5)
        B.txt(540, 892, "%tw_text3%", "font_xs", B.MUTED, place=5)
        B.txt(540, 948, "%tw_text4%", "font_xs", B.DNG, place=5)
        B.txt(540, 1792, "Swipe to confirm, or press back to cancel", "font_xs", B.MUTED, place=5)
    return _xml(build)

def flash_block():
    def build():
        _card_block(36, 330, 1008, 540)
        B.txt(100, 364, "ZIP INSTALL", "font_lbl", B.WARN)
        B.txt(100, 412, "This can install incompatible software", "font_xs", B.TEXT)
        B.txt(100, 456, "and make the phone unusable.", "font_xs", B.TEXT)
        B.txt(100, 540, "FILE", "font_lbl", B.MUTED)
        B.txt(100, 580, "%tw_file%", "font_xs", B.TEXT)
        B.txt(100, 660, "FOLDER", "font_lbl", B.MUTED)
        B.txt(100, 700, "%tw_zip_location%", "font_xs", B.TEXT)
        B.txt(100, 790, "Press back to cancel adding this zip.", "font_xs", B.MUTED)
    return _xml(build)

def restore_name_block():
    def build():
        B.img(40, 316, "hd_card_name")
        B.txt(72, 334, "BACKUP", "font_lbl", B.MUTED)
        B.txt(72, 374, "%tw_restore_name%", "font_m", B.TEXT)
        B.btn(40, 316, "hd_hit_name", [B.A("set", "tw_backup_rename=%tw_restore_name%"), B.A("set", "tw_fileexists=0"), B.A("page", "renamebackup")])
    return _xml(build)

def hero_block():
    return (NL + '<image><condition var1="tw_operation_status" var2="0"/><image resource="hd_res_ok"/><placement x="280" y="330"/></image>' +
            NL + '<image><condition var1="tw_operation_status" op="!=" var2="0"/><image resource="hd_res_fail"/><placement x="280" y="330"/></image>')

def restyle(s):
    s = list_backgrounds(s)

    def wipe(p):
        if 'hd_cd_' in p or 'hd_card_name' in p: return p   # already restyled
        p2, n = re.subn(r'(<text style="text_m">\s*<placement x="%col1_x_header%" y="%row4_header_y%"/>\s*<text>\{@factory_reset_hdr=Factory Reset\}</text>\s*</text>).*?(?=<button style=)',
                        lambda m: m.group(1) + NL + wipe_block() + NL, p, count=1, flags=re.S)
        if n != 1: print("stock_extra: page edit skipped (already applied?):", "wipe")
        return p2
    s = _page(s, "wipe", wipe)

    def confirm(p):
        if 'hd_cf_' in p: return p   # already on the hero design
        if 'hd_cd_' in p:            # first restyle (card + side bar): swap it for the hero block
            p2, n = re.subn(r'<image><image resource="hd_cd_.*?press back to cancel</text></text>', lambda m: confirm_block().strip(), p, count=1, flags=re.S)
            if n != 1: print("stock_extra: confirm upgrade skipped")
            return p2
        p2, n = re.subn(r'<text style="text_m_accent">\s*<placement x="%center_x%" y="%row2_y%" placement="5"/>.*?(?=<slider>)',
                        lambda m: confirm_block() + NL, p, count=1, flags=re.S)
        if n != 1: print("stock_extra: page edit skipped (already applied?):", "confirm")
        return p2
    s = _page(s, "confirm_action", confirm)

    def flash(p):
        if 'hd_cd_' in p or 'hd_card_name' in p: return p   # already restyled
        p2, n = re.subn(r'<text style="text_m_accent">\s*<placement x="%center_x%" y="%row2_y%" placement="5"/>.*?(?=<listbox style="options_listbox">)',
                        lambda m: flash_block() + NL, p, count=1, flags=re.S)
        if n != 1: print("stock_extra: page edit skipped (already applied?):", "flash")
        p2 = p2.replace('<placement x="%indent%" y="%row12_y%" w="%content_width%" h="%listbox_options_height%"/>', '<placement x="%indent%" y="900" w="%content_width%" h="%listbox_options_height%"/>', 1)
        return p2
    s = _page(s, "flash_confirm", flash)

    def rsel(p):
        if 'hd_cd_' in p or 'hd_card_name' in p: return p   # already restyled
        p2, n = re.subn(r'<text style="text_m_accent">\s*<placement x="%indent%" y="%row2_y%"/>\s*<text>\{@name=Name:\}</text>.*?</button>',
                        lambda m: restore_name_block(), p, count=1, flags=re.S)
        if n != 1: print("stock_extra: page edit skipped (already applied?):", "restore_select")
        p2 = p2.replace('<placement x="%indent%" y="%row4a_y%" w="%content_width%" h="%partitionlist_backup_height%"/>', '<placement x="%indent%" y="470" w="%content_width%" h="990"/>', 1)
        return p2
    s = _page(s, "restore_select", rsel)

    for name in ("flash_done", "action_complete"):
        s = _page(s, name, lambda p: p if 'hd_res_ok' in p else p.replace('<template name="page"/>', '<template name="page"/>' + hero_block(), 1))

    s = restyle_buttons(s)
    s = add_frames(s)
    s = fixes(s)
    return s

# ------------------------------------------------------------------ review fixes (all idempotent)
SL_RED = '<resource base="slider" used="hd_slider_used_dng" touch="hd_slider_touch_dng"/>'
FAIL_HINT = "Nothing was rebooted. Copy the log, then go back."
OK_COND = '<condition var1="tw_operation_status" var2="0"/>'
FAIL_COND = '<condition var1="tw_operation_status" op="!=" var2="0"/>'

def _sub(s, old, new, tag):
    if new in s:
        return s
    if old not in s:
        print("stock_extra: fix skipped:", tag); return s
    return s.replace(old, new, 1)

def _fail_buttons(back_actions):
    """Back (outline) and Copy log (primary) for a failed operation, plus a plain hint above them."""
    X = B.X
    back = X.bake("Back", "out", None, 488, 104, 44, "hd_g_")
    copy = X.bake("Copy log", "pri", None, 488, 104, 44, "hd_g_")
    acts = "".join('<action function="%s">%s</action>' % a for a in back_actions)
    return (NL + '<text color="#8D96AA">%s<font resource="font_xs"/><placement x="540" y="1800" placement="5"/><text>%s</text></text>' % (FAIL_COND, FAIL_HINT) +
            NL + '<button>%s<highlight color="#FFFFFF1A"/><placement x="36" y="1872"/><image resource="%s"/><actions>%s</actions></button>' % (FAIL_COND, back, acts) +
            NL + '<button>%s<highlight color="#FFFFFF1A"/><placement x="556" y="1872"/><image resource="%s"/><actions>'
                 '<action function="set">tw_back=main2</action><action function="set">tw_action=copylog</action>'
                 '<action function="set">tw_action_param=</action><action function="set">tw_has_action2=0</action>'
                 '<action function="set">tw_action_text1=Copying log...</action><action function="set">tw_action_text2=</action>'
                 '<action function="set">tw_complete_text1=Log saved to internal storage</action>'
                 '<action function="page">action_page</action></actions></button>' % (FAIL_COND, copy))

def fixes(s):
    T4, T5 = "\n" + "\t" * 4, "\n" + "\t" * 5
    # reboot_system_routine never set tw_reboot_param, so rebootcheck rebooted to whatever was picked last
    s = _page(s, "reboot_system_routine", lambda p: _sub(p, '<action function="set">tw_action_param=system</action>',
              '<action function="set">tw_action_param=system</action>' + T4 + '<action function="set">tw_reboot_param=system</action>', "reboot_param"))
    s = _page(s, "clear_vars", lambda p: _sub(p, '<action function="set">tw_action_param=</action>',
              '<action function="set">tw_action_param=</action>' + T4 + '<action function="set">tw_reboot_param=</action>' + T4 + '<action function="set">hd_cf_dng=0</action>', "clear_vars"))
    # one sentence per line on the "no OS" confirm
    s = s.replace("tw_text1={@no_os1=No OS Installed! Are you}", "tw_text1=No OS is installed")
    s = s.replace("tw_text2={@no_osrb=sure you wish to reboot?}", "tw_text2=The phone may not start. Reboot anyway?")
    s = s.replace("tw_text2={@no_ospo=sure you wish to power off?}", "tw_text2=Power off anyway?")

    # failure pages: no reboot or wipe offered; Back + Copy log instead
    def flash_done(p):
        if FAIL_HINT in p: return p
        p = re.sub(r'(<button>\s*<condition var1="tw_ab_device" var2="[01]"/>)', lambda m: m.group(1) + OK_COND, p)
        p = p.replace('<action function="set">tw_back=main2</action>' + T5 + '<action function="page">reboot</action>',
                      '<action function="set">hd_tab=4</action>' + T5 + '<action function="page">main2</action>')
        i = p.index('<action>' + T4 + '<touch key="back"/>')
        return p[:i] + _fail_buttons([("set", "tw_clear_destination=install"), ("page", "clear_vars")]).lstrip() + NL + p[i:]
    s = _page(s, "flash_done", flash_done)

    def action_complete(p):
        if FAIL_HINT in p: return p
        p = p.replace('<text style="text_l">' + T4 + '<placement x="%col1_x_header%" y="%row3_header_y%"/>' + T4 + '<text>%tw_complete_text1%</text>',
                      '<text style="text_l">' + OK_COND + T4 + '<placement x="%col1_x_header%" y="%row3_header_y%"/>' + T4 + '<text>%tw_complete_text1%</text>', 1)
        p = p.replace('<text>{@failed=Failed}</text>', '<text>See the log below</text>', 1)
        head = '<text style="text_l">%s<placement x="%%col1_x_header%%" y="%%row3_header_y%%"/><text>Failed</text></text>' % FAIL_COND
        p = p.replace('<template name="page"/>', '<template name="page"/>' + NL + head, 1)
        for res, x in (("hd_g_out_back", 36), ("hd_g_pri_reboot_system", 556)):
            p = p.replace('<button>' + T4 + '<highlight color="#FFFFFF1A"/><placement x="%d" y="1872"/><image resource="%s"/>' % (x, res),
                          '<button>' + OK_COND + T4 + '<highlight color="#FFFFFF1A"/><placement x="%d" y="1872"/><image resource="%s"/>' % (x, res), 1)
        i = p.index('<action>' + T4 + '<touch key="home"/>')
        return p[:i] + _fail_buttons([("set", "tw_clear_destination=%tw_back%"), ("page", "clear_vars")]).lstrip() + NL + p[i:]
    s = _page(s, "action_complete", action_complete)

    # confirm: red swipe when the action erases data
    def confirm(p):
        if "hd_slider_used_dng" in p: return p
        old = re.search(r'<slider>\s*<text>%tw_slider_text%</text>\s*<action function="page">action_page</action>\s*</slider>', p)
        if not old:
            print("stock_extra: fix skipped: confirm slider"); return p
        mk = lambda conds, res: '<slider>%s%s<text>%%tw_slider_text%%</text><action function="page">action_page</action></slider>' % (conds, res)
        new = NL.join((mk('<condition var1="tw_action" var2="wipe"/>', SL_RED),
                       mk('<condition var1="tw_action" op="!=" var2="wipe"/><condition var1="hd_cf_dng" var2="1"/>', SL_RED),
                       mk('<condition var1="tw_action" op="!=" var2="wipe"/><condition var1="hd_cf_dng" op="!=" var2="1"/>', "")))
        return p.replace(old.group(0), new, 1)
    s = _page(s, "confirm_action", confirm)
    for pg, txt in (("wipe", "{@swipe_factory_reset=Swipe to Factory Reset}"), ("advancedwipe", "{@swipe_wipe=Swipe to Wipe}")):
        s = _page(s, pg, lambda p, t=txt: _sub(p, '<slider>' + T4 + '<text>%s</text>' % t, '<slider>' + SL_RED + T4 + '<text>%s</text>' % t, "red slider"))

    # advanced wipe: the selection error replaces the subtitle instead of sitting on the list
    def adv(p):
        if 'partitionlisterror" op="!="' in p: return p
        p = p.replace('<text style="text_m">' + T4 + '<placement x="%col1_x_header%" y="%row4_header_y%"/>' + T4 + '<text>{@advanced_wipe_hdr=Advanced Wipe}</text>',
                      '<text style="text_m"><condition var1="partitionlisterror" op="!=" var2="1"/>' + T4 + '<placement x="%col1_x_header%" y="%row4_header_y%"/>' + T4 + '<text>{@advanced_wipe_hdr=Advanced Wipe}</text>', 1)
        return p.replace('<placement x="%center_x%" y="%row17_y%" placement="5"/>' + T4 + '<text>{@invalid_part_sel=Invalid partition selection}</text>',
                         '<placement x="%col1_x_header%" y="%row4_header_y%"/>' + T4 + '<text>Select at least one partition</text>', 1)
    s = _page(s, "advancedwipe", adv)

    # zip install header: the file name in the small face so long names fit
    s = _page(s, "flash_zip", lambda p: _sub(p, '<text style="text_m">' + T4 + '<placement x="%col1_x_header%" y="%row4_header_y%"/>' + T4 + '<text>%tw_file%</text>',
              '<text color="%text_muted%"><font resource="font_xs"/>' + T4 + '<placement x="%col1_x_header%" y="200"/>' + T4 + '<text>%tw_file%</text>', "flash_zip file"))
    # fastboot reports no progress, so no ring
    s = _page(s, "fastboot", lambda p: p.replace('\n\t\t\t<template name="progress_bar"/>\n', '\n', 1))
    # stock bug: stray page action to a page that does not exist
    s = s.replace('\t\t\t\t<action function="page">partsdcardaction</action>\n', '')
    # accent text: the bright tint passes contrast on the dark surfaces
    s = s.replace('<style name="text_m_accent">\n\t\t\t<font resource="font_m" color="%accent_color%"/>',
                  '<style name="text_m_accent">\n\t\t\t<font resource="font_m" color="%accent_bright%"/>', 1)
    # restore header: shorter sentence so a large free-space number still fits
    s = s.replace("{@restore_sel_store_hdr=Select Backup from %tw_storage_display_name% (%tw_storage_free_size% MB)}", "From %tw_storage_display_name% (%tw_storage_free_size% MB)")
    # settings: the nav bar layout option does nothing in this theme
    s = re.sub(r'\s*<listitem name="\{@rev_navbar_chk=Reversed navbar layout\}">\s*<data variable="tw_samsung_navbar"/>\s*</listitem>', '', s, count=1)
    return s
