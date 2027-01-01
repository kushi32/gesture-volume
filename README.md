<div align="center">

![banner](assets/banner.svg)

# 🤏 Gesture Volume

Control your Windows volume by pinching your thumb and index finger in front of your webcam. Pinch closed = mute, spread apart = full volume.

Built with MediaPipe hand tracking (21 landmarks), OpenCV for the camera feed, and pycaw for Windows audio control.

![Demo: pinch to control volume, fist to mute](assets/demo.gif)

</div>

<details>
<summary><b>how it works</b></summary>

1. mediapipe locates the thumb tip (landmark 4) and index fingertip (landmark 8) each frame.
2. that distance is divided by hand size (wrist to middle-finger base) so camera distance doesn't matter, then mapped to 0-100% volume (clamped). calibrated from real measurements: closed pinch ratio ~0.13 reads 0%.
3. smoothing blends each new reading with the previous value to stop jitter.

the maths lives in `volume_math.py`, separate from webcam code, so it can be unit-tested.

</details>

<details>
<summary><b>run it (windows)</b></summary>

```bash
pip install -r requirements.txt
python main.py
```

press q to quit.

</details>

<details>
<summary><b>tests</b></summary>

```bash
python -m unittest discover tests
```

</details>

<details>
<summary><b>roadmap</b></summary>

- [x] normalise by hand size so camera distance doesn't affect volume
- [x] on-screen volume bar
- [x] mute gesture (hold a fist, open hand to restore)

</details>

## controls

- pinch thumb and index finger close together: quieter, all the way to mute
- spread thumb and index finger apart: louder, up to full volume
- hold a fist: mute; open your hand to restore the volume
- press `q` in the camera window to quit
