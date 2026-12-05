#!/usr/bin/env python3
"""Small engine changes the H-Death theme relies on (gui/gui.cpp, gui/slider.cpp, twrpinstall/twinstall.cpp).

3. Slider: the filled part is drawn to the centre of the thumb, so a round thumb never shows a cut.
4. Zip install progress: zips that never report progress get a creeping percentage, so the ring
   and the number always move. Real progress commands from the updater take over when they arrive.


1. Splash animation: stock TWRP draws the splash page once and releases it, so an
   animation can never play. This loops Update/Render/flip for about 5 seconds.
2. Pull-down console: a drag that starts in the top strip and moves down opens the
   "slideout" console overlay.

Usage: apply_gui_patches.py <bootable/recovery>      (safe to run twice)
"""
import sys, os

root = sys.argv[1]
p = os.path.join(root, "gui", "gui.cpp")
s = open(p, encoding="utf-8").read()
gui_done = "HDEATH_PATCH" in s

def rep(old, new):
    global s
    if gui_done: return
    assert old in s, "pattern not found: " + old[:60]
    s = s.replace(old, new, 1)

rep("""		PageManager::SelectPackage("splash");
		PageManager::Render();
		flip();
		PageManager::ReleasePackage("splash");""",
"""		PageManager::SelectPackage("splash");
		// HDEATH_PATCH: run the splash animation instead of drawing one frame
		for (int hd_i = 0; hd_i < 150; hd_i++) {
			PageManager::Update();
			PageManager::Render();
			flip();
			usleep(33000);
		}
		PageManager::ReleasePackage("splash");""")

rep("""void InputHandler::doTouchStart()
{
	LOGEVENT("TOUCH_START: %d,%d\\n", x, y);""",
"""static int hd_start_y = 0;      // HDEATH_PATCH: where the current touch began
static bool hd_pulled = false;  // HDEATH_PATCH: console already opened by this drag

void InputHandler::doTouchStart()
{
	hd_start_y = y; hd_pulled = false;
	LOGEVENT("TOUCH_START: %d,%d\\n", x, y);""")

rep("""		prevx = x;
		prevy = y;
		if (PageManager::NotifyTouch(TOUCH_DRAG, x, y) > 0)""",
"""		prevx = x;
		prevy = y;
		if (!hd_pulled && hd_start_y < 330 && y - hd_start_y > 220) {
			hd_pulled = true;
			gui_changeOverlay("slideout");
		}
		if (PageManager::NotifyTouch(TOUCH_DRAG, x, y) > 0)""")

if gui_done and "hd_i < 80;" in s:   # older patch: lengthen the splash to about 5 seconds
    s = s.replace("hd_i < 80;", "hd_i < 150;", 1); gui_done = False
if not gui_done:
    open(p, "w", encoding="utf-8").write(s)
    print("gui.cpp patched")

# ---- slider.cpp: fill to the thumb centre ----
sp = os.path.join(root, "gui", "slider.cpp")
t = open(sp, encoding="utf-8").read()
if "HDEATH_PATCH" not in t:
    old = "gr_blit(sSliderUsed->GetResource(), 0, 0, sCurTouchX - mRenderX, mRenderH, mRenderX, mRenderY);"
    assert old in t, "slider pattern"
    new = ("{ /* HDEATH_PATCH */ int hd_w = sCurTouchX - mRenderX + sTouchW / 2; if (hd_w > mRenderW) hd_w = mRenderW;\n"
           "\t\tgr_blit(sSliderUsed->GetResource(), 0, 0, hd_w, mRenderH, mRenderX, mRenderY); }")
    t = t.replace(old, new, 1)
    open(sp, "w", encoding="utf-8").write(t)
    print("slider.cpp patched")

# ---- twinstall.cpp: creeping fallback progress ----
ip = os.path.join(root, "twrpinstall", "twinstall.cpp")
t = open(ip, encoding="utf-8").read()
if "HDEATH_PATCH" not in t:
    def r2(old, new):
        global t
        assert old in t, "twinstall pattern: " + old[:50]
        t = t.replace(old, new, 1)
    r2('#include <unistd.h>\n', '#include <unistd.h>\n#include <thread>\n#include <atomic>\n#include <cmath>\n')
    r2('\tchild_data = fdopen(pipe_fd[0], "r");\n',
       '\tchild_data = fdopen(pipe_fd[0], "r");\n'
       '\t// HDEATH_PATCH: creeping progress for zips that never report any; stops when the zip reports its own\n'
       '\tstatic std::atomic<int> hd_real, hd_stop;\n'
       '\thd_real = 0; hd_stop = 0;\n'
       '\tDataManager::SetValue("ui_progress", 0);\n'
       '\tstd::thread hd_creep([]() {\n'
       '\t\tint t = 0;\n'
       '\t\twhile (!hd_stop && !hd_real) {\n'
       '\t\t\tt++;\n'
       '\t\t\tDataManager::SetValue("ui_progress", (int)(92.0 * (1.0 - exp(-t / 50.0))));\n'
       '\t\t\tusleep(400000);\n'
       '\t\t}\n'
       '\t});\n')
    r2('\t\t} else if (strcmp(command, "progress") == 0) {\n',
       '\t\t} else if (strcmp(command, "progress") == 0) {\n\t\t\thd_real = 1;\n')
    r2('\t\t} else if (strcmp(command, "set_progress") == 0) {\n',
       '\t\t} else if (strcmp(command, "set_progress") == 0) {\n\t\t\thd_real = 1;\n')
    r2('\tfclose(child_data);\n',
       '\tfclose(child_data);\n\thd_stop = 1; hd_creep.join();\n\tDataManager::SetValue("ui_progress", 100);\n')
    open(ip, "w", encoding="utf-8").write(t)
    print("twinstall.cpp patched")
