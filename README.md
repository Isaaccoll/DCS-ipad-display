# DCS-ipad-display
# DCS cockpit view

Use an iPad as a button panel for DCS World, mainly the AH-64D Apache.

- **Panel page:** lamps and switch positions (read-only).
- **MPD bezels page:** MPD bezel buttons (tap to press) for the AH-64D, F/A-18C, AV-8B, F-16C, A-10C, C-130J and CH-47F, plus F-14 TID buttons, with the display pictures in the middle.

**Status:** data link, most buttons and screen capture work on the target PC. The MPD picture export is not yet confirmed. F/A-18C control numbers are unverified.

## Requirements

- Windows PC with DCS and Python 3.9 or later. No extra Python packages.
- iPad on the same network.
- MPD pictures need flat-screen DCS. They do not work in VR.

## Files

| File | Goes where |
|---|---|
| `CockpitView.lua` | `Saved Games\DCS\Scripts\` |
| `server.py`, `capture.py`, `static\` | Keep together in any folder |
| `setup_mfd.py` | Same folder; run once for MPD pictures |

## Install

1. Copy `CockpitView.lua` to `%USERPROFILE%\Saved Games\DCS\Scripts\`.
2. Add this line to the end of `Export.lua` in that folder. Keep any DCS-BIOS or ExportScript lines.

       dofile(lfs.writedir()..[[Scripts\CockpitView.lua]])

3. Run `python server.py`. Allow it through the firewall on **private networks only**: anyone on the network can press buttons.
4. Open the printed address on the iPad. **Share > Add to Home Screen** gives more screen height.
5. Start a mission and sit in the cockpit. The page should say **Live**.

## MPD pictures

1. Run the setup with your main monitor's size, from the project folder:

       python setup_mfd.py 1920 1080 --one-screen

   Leave off `--one-screen` only if a spare monitor sits to the **right** of the main one.
   This writes `Saved Games\DCS\Config\MonitorSetup\CockpitView.lua`. It is a different file from the one in `Scripts`, despite the name.
2. In DCS **Options > System**: Monitors = **CockpitView**, Resolution = what the script printed, Full Screen off. Click OK and restart DCS.
3. On the PC, two flat MPD squares should appear down the right side and stay still when you move your view. If they are not on the PC, they cannot reach the iPad.
4. Restart `server.py` and open **MPD bezels**. Keep other windows off the MPD strip.

**Seats:** pilot and gunner displays share export areas, so the pilot seat may show the gunner's pages.

## Error walkthroughs

### Page says "Waiting for DCS"

1. Be in a cockpit with the mission unpaused.
2. Read the script's own log:

       Get-Content "$env:USERPROFILE\Saved Games\DCS\Logs\CockpitView.log" | Select-Object -Last 15

| Log | Cause and fix |
|---|---|
| No file | Script not loaded. Check the folder and the `dofile` line, and that the file is not `CockpitView.lua.txt`. |
| `no own aircraft` | Not in a cockpit, or the server blocks export. |
| `another export script failed` | Note the message; remove other export lines one at a time to find it. |
| `read error`, `send failed` | The message names the fault. |
| `packets sent` rising, page not live | Check `server.py` is running on this PC and look for `bad packet`. |

### Find a control shows nothing

It lists only controls that change **after** you tap it. Wait for **Live**, tap it, then flick a switch in your own seat.

### "No panel for this aircraft yet"

Add the name shown at the top of the page as a key in `static\buttons.json`.

### Buttons do nothing

Check the seat toggle matches your seat, and that you are in the AH-64D. Look in `CockpitView.log` for `press error`.

### `?` in the middle of the MPDs

The picture request failed. Read the `server.py` window:

- `mfd_screen.json` not found: run `setup_mfd.py` in this folder.
- `No module named 'mss'`: an old server is running. Close it and start this version, which prints `Cockpit server v3`.
- `BitBlt failed`: unlock the PC and keep the screen on.

### "Address already in use"

An old server still holds port 8080. Close every server window, or restart the PC.

### MPD area shows the 3D cockpit, or the picture moves with your view

DCS is not using the layout. Check:

    Select-String "$env:USERPROFILE\Saved Games\DCS\Config\options.lua" -Pattern "multiMonitorSetup"

If it says `1camera`, select **CockpitView** in DCS. If it will not stick, **quit DCS fully**, then:

    $f = "$env:USERPROFILE\Saved Games\DCS\Config\options.lua"
    Copy-Item $f "$f.bak"
    $t = [IO.File]::ReadAllText($f) -replace '(\["multiMonitorSetup"\] = )"[^"]*"', '$1"cockpitview"'
    [IO.File]::WriteAllText($f, $t)

If DCS still ignores it:

    Select-String "$env:USERPROFILE\Saved Games\DCS\Logs\dcs.log" -Pattern "monitor|viewport|CockpitView\.lua" | Select-Object -Last 15

### iPad cannot open the page

Same Wi-Fi (not a guest network), Windows network set to Private, firewall allows Python, and the address starts `http://`.

## Undo

- Remove the `dofile` line from `Export.lua`.
- Set DCS Monitors back to `1camera` and restore your resolution.
