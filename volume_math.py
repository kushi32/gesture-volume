"""Pure maths for Gesture Volume: pinch distance -> volume percent.

Kept separate from webcam code so it can be unit-tested.
"""
import math


def fingertip_distance(thumb, index):
    """Euclidean distance between two (x, y) landmark points."""
    return math.hypot(index[0] - thumb[0], index[1] - thumb[1])


def pinch_to_volume(dist, min_dist=0.02, max_dist=0.20):
    """Map pinch distance to 0-100% volume, clamped to that range."""
    volume = (dist - min_dist) / (max_dist - min_dist) * 100
    return max(0.0, min(100.0, volume))


def smooth(previous, new, alpha=0.7):
    """Blend new reading with previous value to reduce jitter.

    alpha=1 trusts the new reading fully (responsive but jittery);
    alpha=0 never changes (steady but unresponsive).
    """
    return alpha * new + (1 - alpha) * previous


def ratio_to_volume(ratio, min_ratio=0.18, max_ratio=1.10):
    """Map pinch/hand-size ratio to 0-100% volume, clamped.

    Calibrated from real measurements: closed pinch ratio ~0.13,
    comfortable full spread ~1.1-1.6. min_ratio sits above the closed
    jitter band so a closed pinch reliably reads 0%.
    """
    volume = (ratio - min_ratio) / (max_ratio - min_ratio) * 100
    return max(0.0, min(100.0, volume))


FINGERS = [(8, 6), (12, 10), (16, 14), (20, 18)]  # (tip, pip) per finger


def is_fist(landmarks):
    """True if all four fingers are curled (thumb ignored).

    A curled finger's tip folds back closer to the wrist than its
    middle joint (pip); a straight finger's tip is farther. Comparing
    distances (not y-coordinates or fixed thresholds) makes this work
    at any hand rotation and camera distance.
    """
    wrist = landmarks[0]
    for tip_i, pip_i in FINGERS:
        if fingertip_distance(landmarks[tip_i], wrist) >= fingertip_distance(landmarks[pip_i], wrist):
            return False
    return True
