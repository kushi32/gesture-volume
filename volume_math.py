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
