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

## Settings

| Setting | Value | Why |
|---|---|---|
| Canvas and output | 2048x1280 | The encoder distorts sizes that are not a multiple of 128x32 |
| Frame rate | 60 | |
| Encoder | `gstreamer-encoder-h264`, `v4l2h264enc` | |
| Bitrate | 80000 kbps VBR | The driver only produces I-frames, so text needs a high bitrate |
| Format | Hybrid MP4, H.264 + AAC | |

Files grow by about 600 MB per minute.

## Tested

On one tablet (Fedora 44, kernel 7.1.7, Mesa 26.3.2), with a scrolling text image and the desktop's visual effects off: 60.0 fps, 2 of 600 frames rendered late, none skipped by the encoder, about 340 to 370 MB of RAM. With desktop effects on, an earlier 1920x1200 run dropped to about 54 fps.

Not tested yet: live screen capture, long recordings, and audio/video sync.
