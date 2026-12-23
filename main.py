"""Gesture Volume: control Windows volume by pinching thumb and index finger.

Run on Windows with a webcam:
    pip install -r requirements.txt
    python main.py
Press Q to quit.
"""
import cv2
import mediapipe as mp
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
from comtypes import CLSCTX_ALL

from volume_math import fingertip_distance, pinch_to_volume, smooth

THUMB_TIP = 4
INDEX_TIP = 8


def get_volume_control():
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    return interface.QueryInterface(IAudioEndpointVolume)


def main():
    volume_control = get_volume_control()
    hands = mp.solutions.hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
    draw = mp.solutions.drawing_utils
    cap = cv2.VideoCapture(0)
    current = volume_control.GetMasterVolumeLevelScalar() * 100

    while cap.isOpened():
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)  # mirror view feels natural
        results = hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))

        if results.multi_hand_landmarks:
            landmarks = results.multi_hand_landmarks[0]
            draw.draw_landmarks(frame, landmarks, mp.solutions.hands.HAND_CONNECTIONS)
            thumb = landmarks.landmark[THUMB_TIP]
            index = landmarks.landmark[INDEX_TIP]
            dist = fingertip_distance((thumb.x, thumb.y), (index.x, index.y))
            current = smooth(current, pinch_to_volume(dist))
            volume_control.SetMasterVolumeLevelScalar(current / 100, None)

        cv2.putText(frame, f"Volume: {current:.0f}%", (20, 40),
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        cv2.imshow("Gesture Volume (Q to quit)", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
