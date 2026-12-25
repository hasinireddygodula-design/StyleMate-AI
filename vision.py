"""Approximate body-shape estimate. Heuristic on silhouette widths, not a trained classifier."""
def estimate(data):
    try:
        import cv2, numpy as np
    except ImportError:
        raise ValueError("Photo tools are not installed. Select your body type manually.")
    im = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR) if data[:3] == b"\xff\xd8\xff" or data[:8] == b"\x89PNG\r\n\x1a\n" else None
    if im is None: raise ValueError("Upload a valid JPG or PNG image.")
    s = min(1, 1200/max(im.shape[:2])); im = cv2.resize(im, None, fx=s, fy=s)
    jpg = cv2.imencode(".jpg", im)[1].tobytes()  # re-encoding strips metadata
    try:
        import mediapipe as mp
        with mp.solutions.pose.Pose(static_image_mode=True, enable_segmentation=True) as pose:
            r = pose.process(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
    except (ImportError, AttributeError):
        return None, jpg
    if not r.pose_landmarks: return None, jpg
    p = r.pose_landmarks.landmark
    if min(p[i].visibility for i in (11,12,23,24)) < .5: return None, jpg
    h = im.shape[0]; sy = (p[11].y+p[12].y)/2; hy = (p[23].y+p[24].y)/2
    cx = int((p[23].x+p[24].x)/2*im.shape[1])
    def width(t):
        y = min(h-1, max(0, int((sy+(hy-sy)*t)*h))); row = r.segmentation_mask[y] > .5
        if not 0 <= cx < len(row) or not row[cx]: return 0
        l = rt = cx
        while l > 0 and row[l-1]: l -= 1
        while rt < len(row)-1 and row[rt+1]: rt += 1
        return rt-l
    sh, waist, hip = width(.12), width(.65), width(1.05)
    if not (sh and waist and hip): return None, jpg
    if waist > max(sh, hip)*.95: kind = "Apple"
    elif hip > sh*1.08: kind = "Pear"
    elif sh > hip*1.1: kind = "Inverted Triangle"
    elif waist < min(sh, hip)*.8: kind = "Hourglass"
    else: kind = "Rectangle"
    return kind, jpg
