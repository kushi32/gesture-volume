"""Gesture Volume: control Windows volume by pinching thumb and index finger.

Run on Windows with a webcam:
    pip install -r requirements.txt
    python main.py
Press Q to quit. The hand_landmarker.task model downloads automatically
on first run.
"""
import time
import urllib.request
from pathlib import Path

import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from pycaw.pycaw import AudioUtilities

from volume_math import fingertip_distance, is_fist, ratio_to_volume, smooth

THUMB_TIP = 4
INDEX_TIP = 8
WRIST = 0
MIDDLE_MCP = 9  # base of middle finger; wrist->here = hand size
MODEL_PATH = Path(__file__).parent / "hand_landmarker.task"
MODEL_URL = ("https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
             "hand_landmarker/float16/1/hand_landmarker.task")


def ensure_model():
    if not MODEL_PATH.exists():
        print("Downloading hand landmark model (first run only)...")
        urllib.request.urlretrieve(MODEL_URL, MODEL_PATH)


def make_detector():
    options = vision.HandLandmarkerOptions(
        base_options=python.BaseOptions(model_asset_path=str(MODEL_PATH)),
        running_mode=vision.RunningMode.VIDEO,
        num_hands=1,
        min_hand_detection_confidence=0.7,
    )
    return vision.HandLandmarker.create_from_options(options)


def draw_volume_bar(frame, volume):
    """Vertical bar on the right; fill anchored at the bottom.

    Image coordinates: origin top-left, y grows downward, so the fill's
    top edge is bar_bottom - fill_height.
    """
    h, w = frame.shape[:2]
    bar_x, bar_w = w - 60, 30
    bar_top, bar_bottom = 80, h - 80
    bar_h = bar_bottom - bar_top
    cv2.rectangle(frame, (bar_x, bar_top), (bar_x + bar_w, bar_bottom), (80, 80, 80), 2)
    fill_h = int(bar_h * volume / 100)
    if fill_h > 0:
        cv2.rectangle(frame, (bar_x, bar_bottom - fill_h),
                      (bar_x + bar_w, bar_bottom), (0, 255, 0), -1)


def main():
    ensure_model()
    volume_control = AudioUtilities.GetSpeakers()  # .volume_percent is 0-100
    detector = make_detector()
    cap = cv2.VideoCapture(0)
    current = volume_control.volume_percent
    muted = False
    saved_volume = current
    fist_frames = 0
    start = time.time()

    while cap.isOpened():
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)  # mirror view feels natural
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        timestamp_ms = int((time.time() - start) * 1000)
        result = detector.detect_for_video(image, timestamp_ms)

        if result.hand_landmarks:
            landmarks = result.hand_landmarks[0]
            thumb, index = landmarks[THUMB_TIP], landmarks[INDEX_TIP]
            dist = fingertip_distance((thumb.x, thumb.y), (index.x, index.y))
            wrist, middle = landmarks[WRIST], landmarks[MIDDLE_MCP]
            hand_size = fingertip_distance((wrist.x, wrist.y), (middle.x, middle.y))
            points = [(lm.x, lm.y) for lm in landmarks]
            fist_frames = fist_frames + 1 if is_fist(points) else 0
            if fist_frames >= 5 and not muted:
                muted, saved_volume = True, current
                volume_control.volume_percent = 0
            elif fist_frames == 0 and muted:
                muted = False
                current = saved_volume
                volume_control.volume_percent = current
            if not muted:
                current = smooth(current, ratio_to_volume(dist / hand_size))
                volume_control.volume_percent = current
            h, w = frame.shape[:2]
            for point in (thumb, index):
                cv2.circle(frame, (int(point.x * w), int(point.y * h)), 10, (0, 255, 0), -1)
            cv2.line(frame, (int(thumb.x * w), int(thumb.y * h)),
                     (int(index.x * w), int(index.y * h)), (0, 255, 0), 2)

        cv2.putText(frame, "MUTED (open hand to restore)" if muted else f"Volume: {current:.0f}%", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        draw_volume_bar(frame, 0 if muted else current)
        cv2.imshow("Gesture Volume (Q to quit)", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    detector.close()


if __name__ == "__main__":
    main()
