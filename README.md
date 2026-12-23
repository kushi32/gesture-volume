# 🤏 Gesture Volume

Control your Windows volume by pinching your thumb and index finger in front of your webcam. Pinch closed = mute, spread apart = full volume.

Built with MediaPipe hand tracking (21 landmarks), OpenCV for the camera feed, and pycaw for Windows audio control.

## How it works

1. MediaPipe locates the thumb tip (landmark 4) and index fingertip (landmark 8) each frame.
2. The distance between them is mapped to 0-100% volume (clamped).
3. Smoothing blends each new reading with the previous value to stop jitter.

The maths lives in `volume_math.py`, separate from webcam code, so it can be unit-tested.

## Run it (Windows)

```bash
pip install -r requirements.txt
python main.py
```

Press Q to quit.

## Tests

```bash
python -m unittest discover tests
```

## Roadmap

- [ ] Normalise by hand size so camera distance doesn't affect volume
- [ ] On-screen volume bar
- [ ] Mute gesture (fist)
