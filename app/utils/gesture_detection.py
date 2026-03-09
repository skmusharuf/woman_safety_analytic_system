try:
    import mediapipe as mp
    mp_pose = mp.solutions.pose
except Exception as e:
    print("MediaPipe load error:", e)

def detect_distress(landmarks):
    """
    Detect distress gesture when both hands
    are raised above nose level.
    """

    left = landmarks.get("left_wrist")
    right = landmarks.get("right_wrist")
    nose = landmarks.get("nose")

    if not left or not right or not nose:
        return False

    # if wrists above nose → distress gesture
    if left[1] < nose[1] and right[1] < nose[1]:
        return True

    return False