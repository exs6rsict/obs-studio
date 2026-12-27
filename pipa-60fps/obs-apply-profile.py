"""Set an OBS Rust profile up for 60 fps screen recording. Usage: obs-apply-profile.py CONFIG_DIR   (OBS must be closed)"""
import json, re, shutil, sys, time
from pathlib import Path
base = Path(sys.argv[1]) / "basic"; prof = base / "profiles/Untitled"; ini = prof / "basic.ini"; scene = base / "scenes/Untitled.json"
bak = Path(sys.argv[1]) / f"backup-{time.strftime('%Y%m%d-%H%M%S')}"; bak.mkdir()
for f in (ini, scene): shutil.copy2(f, bak)

rec = Path.home() / "Videos/Screencasts"
want = {"Output": {"Mode": "Advanced"},
        "AdvOut": {"RecType": "Standard", "RecFilePath": str(rec), "RecFormat2": "hybrid_mp4", "RecTracks": "1", "RecEncoder": "gstreamer-encoder-h264", "RecAudioEncoder": "ffmpeg_aac"},
        "Video": {"BaseCX": "2048", "BaseCY": "1280", "OutputCX": "2048", "OutputCY": "1280", "FPSType": "0", "FPSCommon": "60"}}
out, sec = [], None
for line in ini.read_text().splitlines():
    if m := re.fullmatch(r"\[(.+)\]", line): sec = m[1]
    elif "=" in line and (k := line.split("=", 1)[0]) in want.get(sec, {}): line = f"{k}={want[sec].pop(k)}"
    out.append(line)
assert not any(want.values()), f"missing keys: {want}"

d = json.loads(scene.read_text()); s = next(x for x in d["sources"] if x["name"] == "Scene")
assert not s["settings"]["items"], "scene is no longer empty"
# the portal sends the screen upright but still reports the panel's rotation, so OBS turns it to portrait: turn it back
s["settings"]["items"] = [{"name": "Layar", "id": 1, "visible": True, "locked": True, "rot": 90.0, "pos": {"x": 1024.0, "y": 640.0}, "scale": {"x": 1.0, "y": 1.0}, "align": 0,
                           "bounds_type": 2, "bounds_align": 0, "bounds": {"x": 1280.0, "y": 2048.0}}]
s["settings"]["id_counter"] = 1
d["sources"].append({"id": "pipewire-screen-capture-source", "versioned_id": "pipewire-screen-capture-source", "name": "Layar", "settings": {"ShowCursor": True}})
rec.mkdir(parents=True, exist_ok=True)
ini.write_text("\n".join(out) + "\n")
(prof / "recordEncoder.json").write_text(json.dumps({"encoder_type": "v4l2h264enc", "bitrate": 80000, "rate_control": "VBR", "keyint_sec": 2}))
scene.write_text(json.dumps(d, indent=4)); print("ok, backup:", bak)
