#!/usr/bin/env python3
"""Two small changes to TWRP's gui/gui.cpp that the H-Death theme relies on.

1. Splash animation: stock TWRP draws the splash page once and releases it, so an
   animation can never play. This loops Update/Render/flip for about 2.6 seconds.
2. Pull-down console: a drag that starts in the top strip and moves down opens the
   "slideout" console overlay.

Usage: apply_gui_patches.py <bootable/recovery>      (safe to run twice)
"""
import sys, os

root = sys.argv[1]
p = os.path.join(root, "gui", "gui.cpp")
s = open(p, encoding="utf-8").read()
if "HDEATH_PATCH" in s:
    print("gui.cpp already patched"); sys.exit(0)

def rep(old, new):
    global s
    assert old in s, "pattern not found: " + old[:60]
    s = s.replace(old, new, 1)

rep("""		PageManager::SelectPackage("splash");
		PageManager::Render();
		flip();
		PageManager::ReleasePackage("splash");""",
"""		PageManager::SelectPackage("splash");
		// HDEATH_PATCH: run the splash animation instead of drawing one frame
		for (int hd_i = 0; hd_i < 80; hd_i++) {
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

open(p, "w", encoding="utf-8").write(s)
print("gui.cpp patched")
