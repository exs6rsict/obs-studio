# 60 fps screen recording on the Xiaomi Pad 6 (pipa, SM8250)

Settings and an encoder plugin patch that make OBS-Studio-Rust record 2048x1280 at 60 fps with the tablet's video chip (`qcom-iris`). Software x264 cannot keep up at this size.

- `obs-gstreamer-v4l2.patch`: for [obs-gstreamer](https://github.com/fzwoch/obs-gstreamer) at `9ccb9f5` (GPL-2.0). Adds the `v4l2h264enc` encoder, and rewrites every frame as an IDR frame so that players can open the file and seek.
- `obs-apply-profile.py`: sets the profile and adds a screen capture source to the scene.

## Use

Needs the `obs-studio-rust` RPM from this fork's releases, gcc, and on Fedora `gstreamer1-devel gstreamer1-plugins-base-devel gstreamer1-plugins-bad-free gstreamer1-plugins-good`. Run this from this folder:

```sh
here=$PWD
git clone https://github.com/fzwoch/obs-gstreamer.git /tmp/obs-gstreamer && cd /tmp/obs-gstreamer
git checkout 9ccb9f5 && git apply "$here/obs-gstreamer-v4l2.patch" && sh build.sh
install -D obs-gstreamer.so ~/.local/share/obs-studio/plugins/obs-gstreamer/obs-gstreamer.so
# start OBS once so that it creates the default "Untitled" profile and scene, then close it
python3 "$here/obs-apply-profile.py" ~/.config/obs-studio-rust
```

The script expects the default, empty scene. It saves the old profile and scene in `backup-<date>` in the same config folder.

The first time OBS opens, the portal asks what to share: tick **Allow a restore token** and choose the screen. OBS then captures it on every start without asking.

The source is turned for the tablet held in landscape, with Hyprland 0.57.2 and xdg-desktop-portal-hyprland 1.5.0. If your picture is sideways, set the rotation of the "Layar" source to 0 and its bounding box to 2048x1280.

## Settings

| Setting | Value | Why |
|---|---|---|
| Canvas and output | 2048x1280 | The encoder distorts sizes that are not a multiple of 128x32 |
| Frame rate | 60 | |
| Encoder | `gstreamer-encoder-h264`, `v4l2h264enc` | |
| Bitrate | 80000 kbps VBR | The driver only produces I-frames, so text needs a high bitrate |
| Format | Hybrid MP4, H.264 + AAC | |
| Folder | `~/Videos/Screencasts` | |
| Source rotation | 90 degrees | The portal and OBS both apply the panel's rotation |

Files grow by about 600 MB per minute.

## Tested

On one tablet (Fedora 44, kernel 7.1.7, Mesa 26.3.2), recording the live screen for 15 to 31 seconds:

| | Desktop effects off | Desktop effects on |
|---|---|---|
| Frames rendered late | 2.1 to 2.5% | 10.3% |
| Frames skipped by the encoder | 0 to 1.5% | 2.7% |
| RAM used by OBS | about 250 MB | about 260 MB |

The GPU is the limit, so turn off blur, shadows and animations while recording.

Not tested yet: long recordings, audio/video sync, and recording while a heavy game runs.
