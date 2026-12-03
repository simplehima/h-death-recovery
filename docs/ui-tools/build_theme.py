"""Build the H-Death theme XML from the stock TWRP 12.1 portrait_hdpi sources in ../src_orig.
Usage: python -I build_theme.py
Output: ../theme/bootable/recovery/gui/theme/{common/portrait.xml, portrait_hdeath/{ui.xml,splash.xml}}
"""
import os, re, sys, subprocess
import xml.dom.minidom

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "src_orig")
ROOT = os.path.join(HERE, "..", "theme", "bootable", "recovery", "gui", "theme")
THEME = os.path.join(ROOT, "portrait_hdeath")
COMMON = os.path.join(ROOT, "common")
os.makedirs(os.path.join(THEME, "images"), exist_ok=True)
os.makedirs(COMMON, exist_ok=True)

H = 2248                         # usable GUI height (2340 - TW_Y_OFFSET 92)
K_NUM, K_DEN = 37, 32            # vertical scale of the stock 1920-high grid

def S(v):
    return int(round(int(v) * K_NUM / K_DEN))

def read(n):
    with open(os.path.join(SRC, n), encoding="utf-8") as f:
        return f.read()

# =============================== ui.xml ===============================
ui = read("ui.xml")

ui = ui.replace('<resolution width="1080" height="1920"/>', '<resolution width="1080" height="%d"/>' % H)
ui = ui.replace("<author>TeamWin</author>", "<author>H-Death (@Hima_Simple, @Death_s2)</author>")
ui = ui.replace("<title>Backup Naowz</title>", "<title>H-Death</title>")
ui = ui.replace("<description>Default basic theme</description>", "<description>H-Death Recovery dark theme</description>")

# fonts (keep font_m line format: libguitwrp parses it)
ui = ui.replace('name="font_l" filename="RobotoCondensed-Regular.ttf" size="54"', 'name="font_l" filename="RobotoCondensed-Regular.ttf" size="60"')
ui = ui.replace('name="font_s" filename="RobotoCondensed-Regular.ttf" size="36"', 'name="font_s" filename="RobotoCondensed-Regular.ttf" size="34"')

# new image resources
cards = ["install", "backup", "restore", "mount", "settings", "advanced", "reboot", "wipe"]
extra = "".join('\t\t<image name="card_%s" filename="card_%s"/>\n' % (c, c) for c in cards)
extra += '\t\t<image name="info_card" filename="info_card"/>\n'
anchor = '\t\t<image name="main_button_half_height_full_width" filename="main_button_half_height_full_width"/>\n'
assert anchor in ui
ui = ui.replace(anchor, anchor + extra)

# ---- variables: scale vertical metrics ----
SKIP = {"fileselector_separatorheight", "tab_indicator_height", "slidervalue_lineh", "input_line_width"}
def scale_var(m):
    name, val = m.group(1), m.group(2)
    if name in SKIP or not re.fullmatch(r"-?\d+", val):
        return m.group(0)
    if name.endswith("_y") or name.endswith("_height") or name in ("fastscroll_recth", "slidervalue_sliderh", "tab_y"):
        return '<variable name="%s" value="%d"/>' % (name, S(val))
    return m.group(0)
ui = re.sub(r'<variable name="(\w+)" value="([^"]*)"/>', scale_var, ui)

OVERRIDE = {
    "screen_height": str(H),
    "status_height": "84",
    "header_height": "296",
    "navbar_height": "176", "navbar_y": "2072", "navbar_btn_y": "2160", "row25_y": "2072",
    "keyboard_y": "1328", "keyboard_terminal_y": "1218",
    "row3_header_y": "104", "row4_header_y": "192",
    "status_topalign_header_y": "10", "status_centeralign_header_y": "16", "status_bottomalign_header_y": "24",
    # colours
    "background_color": "#0A0C11", "accent_color": "#8A4BFF", "accent_color_semitransparent": "#8A4BFF30",
    "text_color": "#ECEFF6", "text_button_color": "#ECEFF6",
    "text_success_color": "#3DDC97", "text_fail_color": "#FF4D6A",
    "highlight_color": "#00000066", "caps_highlight_color": "#8A4BFF55",
    "warning": "#FFC857", "error": "#FF4D6A", "highlight": "#8A4BFF",
    "fileselector_linecolor": "#262D3E", "fileselector_highlight_color": "#8A4BFF40",
}
for k, v in OVERRIDE.items():
    pat = re.compile(r'(<variable name="%s" value=")[^"]*("/>)' % re.escape(k))
    assert pat.search(ui), k
    ui = pat.sub(lambda m: m.group(1) + v + m.group(2), ui, count=1)

newvars = '''
		<variable name="surface_color" value="#141821"/>
		<variable name="surface_alt" value="#1B2030"/>
		<variable name="status_bg" value="#07080C"/>
		<variable name="nav_bg" value="#0F1219"/>
		<variable name="text_muted" value="#8D96AA"/>
		<variable name="accent_bright" value="#B48CFF"/>
		<variable name="danger_color" value="#FF4D6A"/>
		<variable name="line_color" value="#262D3E"/>
'''
ui = ui.replace('\t\t<variable name="transparent" value="#00000000"/>', '\t\t<variable name="transparent" value="#00000000"/>' + newvars.rstrip("\n"))

# ---- page template ----
a = ui.index('<template name="page">')
b = ui.index("</template>", a)
page = ui[a:b]

page = page.replace('''<fill color="%accent_color%">
				<placement x="0" y="0" w="%screen_width%" h="%header_height%"/>
			</fill>''', '''<fill color="%surface_color%">
				<placement x="0" y="0" w="%screen_width%" h="%header_height%"/>
			</fill>

			<fill color="%accent_color%">
				<placement x="0" y="290" w="%screen_width%" h="6"/>
			</fill>''')
page = page.replace('<fill color="#00000030">', '<fill color="%status_bg%">')
page = page.replace('<text color="%text_color%">', '<text color="%text_muted%">')
page = page.replace('''<fill color="#000000">
				<condition var1="tw_busy" var2="0"/>
				<placement x="0" y="%navbar_y%" w="%screen_width%" h="%navbar_height%"/>
			</fill>''', '''<fill color="%nav_bg%">
				<condition var1="tw_busy" var2="0"/>
				<placement x="0" y="%navbar_y%" w="%screen_width%" h="%navbar_height%"/>
			</fill>

			<fill color="%line_color%">
				<condition var1="tw_busy" var2="0"/>
				<placement x="0" y="%navbar_y%" w="%screen_width%" h="2"/>
			</fill>''')
assert "nav_bg" in page and "surface_color" in page and "status_bg" in page
ui = ui[:a] + page + ui[b:]

# ---- tab templates: band colour ----
ui = ui.replace('<fill color="%accent_color%">\n\t\t\t\t<placement x="0" y="row1_y" w="%screen_width%" h="tab_height"/>',
                '<fill color="%surface_color%">\n\t\t\t\t<placement x="0" y="row1_y" w="%screen_width%" h="tab_height"/>')

# ---- keyboards ----
def kb(m):
    return m.group(1) + str(S(m.group(2))) + '"'
ui = re.sub(r'(<keysize height=")(\d+)"', kb, ui)
ui = re.sub(r'(<row1 key01="155:k:29")', r'\1', ui)
ui = ui.replace('<placement x="0" y="%keyboard_y%" w="1080" h="644"/>', '<placement x="0" y="%keyboard_y%" w="1080" h="744"/>')
ui = ui.replace('<placement x="0" y="%keyboard_terminal_y%" w="%screen_width%" h="96"/>', '<placement x="0" y="%keyboard_terminal_y%" w="%screen_width%" h="111"/>')
ui = ui.replace('<background color="#111111"/>', '<background color="#0D1017"/>')
ui = ui.replace('<key-alphanumeric color="#111111" font="keylabel" textcolor="#EEEEEE"/>', '<key-alphanumeric color="#1B2030" font="keylabel" textcolor="#ECEFF6"/>')
ui = ui.replace('<key-other color="#111111" font="keylabel-small" textcolor="#5b5b5bff"/>', '<key-other color="#141821" font="keylabel-small" textcolor="#8D96AAff"/>')
ui = ui.replace('textcolor="#5b5b5bff" x="12"', 'textcolor="#8D96AAff" x="12"')
ui = ui.replace('<ctrlhighlight color="#0090CA80"/>', '<ctrlhighlight color="#8A4BFF80"/>')

with open(os.path.join(THEME, "ui.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write(ui)

# ============================== splash.xml ==============================
sp = read("splash.xml")
sp = sp.replace('<resolution width="1080" height="1920"/>', '<resolution width="1080" height="%d"/>' % H)
sp = sp.replace("<author>TeamWin</author>", "<author>H-Death</author>").replace("<title>TWRP</title>", "<title>H-Death</title>")
sp = sp.replace('value="1920"', 'value="%d"' % H)
sp = sp.replace('#222222', '#0A0C11').replace('name="header_color" value="#555555"', 'name="header_color" value="#8D96AA"').replace('#0090CA', '#8A4BFF')
sp = sp.replace('''			<fill color="%header_color%">
				<placement x="0" y="0" w="%screen_width%" h="456"/>
			</fill>

''', '')
sp = sp.replace('<placement x="540" y="456" placement="4"/>', '<placement x="540" y="900" placement="4"/>')
sp = sp.replace('<placement x="540" y="1540" placement="4"/>', '<placement x="540" y="1320" placement="4"/>')
sp = sp.replace('<placement x="540" y="1590" placement="5"/>', '<placement x="540" y="1390" placement="5"/>')
sp = sp.replace("Recovery Project %tw_version%", "%tw_version%")
with open(os.path.join(THEME, "splash.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write(sp)

# ============================ common/portrait.xml ============================
pt = read("common_portrait.xml")
pt = pt.replace('<fill color="%text_color%">', '<fill color="%accent_bright%">')   # active-tab indicators
pt = pt.replace('<fill color="#000000">', '<fill color="%nav_bg%">')
pt = pt.replace('h="%navbar_height"/>', 'h="%navbar_height%"/>')

CARDS = [  # name, card image, label string, action xml
    ("install", "card_install", "{@install_btn=Install}", '<actions><action function="queueclear"/><action function="set">tw_selectimage=0</action><action function="page">install</action></actions>', 0, 0),
    ("wipe", "card_wipe", "{@wipe_btn=Wipe}", '<action function="page">wipe</action>', 1, 0),
    ("backup", "card_backup", "{@backup_btn=Backup}", '<action function="page">backup</action>', 0, 1),
    ("restore", "card_restore", "{@restore_btn=Restore}", '<action function="page">restore</action>', 1, 1),
    ("mount", "card_mount", "{@mount_btn=Mount}", '<action function="page">mount</action>', 0, 2),
    ("settings", "card_settings", "{@settings_btn=Settings}", '<action function="page">settings</action>', 1, 2),
    ("advanced", "card_advanced", "{@advanced_btn=Advanced}", '<action function="page">advanced</action>', 0, 3),
    ("reboot", "card_reboot", "{@reboot_btn=Reboot}", '<action function="page">reboot</action>', 1, 3),
]
CX = (36, 540); CY0, CSTEP = 320, 330
body = []
for name, img, label, act, col, row in CARDS:
    x, y = CX[col], CY0 + CSTEP * row
    body.append('''			<button>
				<placement x="%d" y="%d"/>
				<highlight color="%%highlight_color%%"/>
				<image resource="%s"/>
				%s
			</button>
			<text color="%s">
				<font resource="font_l"/>
				<placement x="%d" y="%d"/>
				<text>%s</text>
			</text>
''' % (x, y, img, act, "%text_color%", x + 40, y + 222, label))

main2 = '''		<page name="main2">
			<template name="page"/>

			<text color="%text_color%">
				<font resource="font_l"/>
				<placement x="%col1_x_header%" y="%row3_header_y%"/>
				<text>H-Death Recovery</text>
			</text>

			<text color="%accent_bright%">
				<font resource="font_m"/>
				<placement x="%col1_x_header%" y="%row4_header_y%"/>
				<text>SM-A556E  |  %tw_version%</text>
			</text>

''' + "\n".join(body) + '''
			<image>
				<placement x="36" y="1664"/>
				<image resource="info_card"/>
			</image>

			<text color="%text_muted%">
				<font resource="font_s"/>
				<placement x="76" y="1716"/>
				<text>Telegram</text>
			</text>
			<text color="%text_color%">
				<font resource="font_m"/>
				<placement x="260" y="1710"/>
				<text>@Hima_Simple   @Death_s2</text>
			</text>

			<text color="%text_muted%">
				<font resource="font_s"/>
				<placement x="76" y="1776"/>
				<text>Support</text>
			</text>
			<text color="%accent_bright%">
				<font resource="font_m"/>
				<placement x="260" y="1770"/>
				<text>t.me/GalaxyA55Global</text>
			</text>

			<fill color="%line_color%">
				<placement x="76" y="1846" w="928" h="2"/>
			</fill>

			<text color="%text_muted%">
				<font resource="font_s"/>
				<placement x="76" y="1876"/>
				<text>Device</text>
			</text>
			<text color="%text_color%">
				<font resource="font_m"/>
				<placement x="260" y="1870"/>
				<text>Galaxy A55 (SM-A556E)</text>
			</text>

			<text color="%text_muted%">
				<font resource="font_s"/>
				<placement x="76" y="1936"/>
				<text>Build</text>
			</text>
			<text color="%text_color%">
				<font resource="font_m"/>
				<placement x="260" y="1930"/>
				<text>%tw_version%</text>
			</text>
		</page>
'''
a = pt.index('<page name="main2">')
b = pt.index('<page name="install">')
# keep indentation of the page that follows
pt = pt[:a] + main2.lstrip("\t") .replace("<page", "<page", 1) + "\n\t\t" + pt[b:]
pt = pt[:a] + "\t\t" * 0 + pt[a:]  # no-op, keeps flow readable
with open(os.path.join(COMMON, "portrait.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write(pt)

# ============================ validation ============================
for p in (os.path.join(THEME, "ui.xml"), os.path.join(THEME, "splash.xml"), os.path.join(COMMON, "portrait.xml")):
    xml.dom.minidom.parse(p)
    print("well-formed:", os.path.relpath(p, ROOT))
