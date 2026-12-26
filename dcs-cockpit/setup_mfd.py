"""Usage: python setup_mfd.py WIDTH HEIGHT [--one-screen]   (main monitor size in pixels)"""
import json, sys
from pathlib import Path

if len(sys.argv) < 3:
    sys.exit(__doc__)
w, h = int(sys.argv[1]), int(sys.argv[2])
one = "--one-screen" in sys.argv
size = min(512, h // 2)
main = w - size if one else w          # MPDs sit in a column starting at x = main
boxes = {"L": [main, 0, size, size], "R": [main, size, size, size]}
(Path(__file__).parent / "mfd_screen.json").write_text(json.dumps(boxes))

def view(name):
    x, y, bw, bh = boxes[name]
    return f"{{ x = {x}; y = {y}; width = {bw}; height = {bh}; }}"

lua = f"""_ = function(p) return p end
name = _('CockpitView')
description = 'Apache MPDs for the iPad'
Viewports = {{ Center = {{ x = 0; y = 0; width = {main}; height = {h}; viewDx = 0; viewDy = 0; aspect = {main / h:.6f}; }} }}
LEFT_MFCD = {view("L")}
RIGHT_MFCD = {view("R")}
UIMainView = Viewports.Center
GU_MAIN_VIEWPORT = Viewports.Center
"""
dest = Path.home() / "Saved Games" / "DCS" / "Config" / "MonitorSetup"
dest.mkdir(parents=True, exist_ok=True)
(dest / "CockpitView.lua").write_text(lua)
print(f"Wrote {dest / 'CockpitView.lua'}")
print(f"In DCS set Resolution to {w if one else w + size} x {h}, Monitors to CockpitView, Full Screen off.")
