import cv2, math
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

options = vision.PoseLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path="pose_landmarker_heavy.task"),
    running_mode=vision.RunningMode.IMAGE)
landmarker = vision.PoseLandmarker.create_from_options(options)

frame = cv2.imread("test.jpg")
h, w = frame.shape[:2]
rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
result = landmarker.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))

def get_angle(a, b, c):
    """算 b 點的夾角（a-b-c），單位：度"""
    ang = math.degrees(math.atan2(c[1]-b[1], c[0]-b[0]) -
                       math.atan2(a[1]-b[1], a[0]-b[0]))
    ang = abs(ang)
    return 360 - ang if ang > 180 else ang

# 要量的關節：名稱 → (端點1, 中心點, 端點2)
JOINTS = {
    "R_elbow": (12, 14, 16),   # 右肩-右肘-右腕
    "L_elbow": (11, 13, 15),
    "R_knee":  (24, 26, 28),   # 右髖-右膝-右踝
    "L_knee":  (23, 25, 27),
}

if result.pose_landmarks:
    lm = result.pose_landmarks[0]
    pt = lambda i: (int(lm[i].x * w), int(lm[i].y * h))   # 編號 → 像素座標

    for name, (a, b, c) in JOINTS.items():
        angle = get_angle(pt(a), pt(b), pt(c))
        vis = min(lm[a].visibility, lm[b].visibility, lm[c].visibility)
        print(f"{name}: {angle:.1f} 度   (可見度 {vis:.2f})")

        cv2.line(frame, pt(a), pt(b), (0, 255, 0), 3)
        cv2.line(frame, pt(b), pt(c), (0, 255, 0), 3)
        cv2.putText(frame, f"{angle:.0f}", (pt(b)[0] + 8, pt(b)[1]),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
else:
    print("沒有偵測到人")

cv2.imwrite("result_angle.jpg", frame)
print("已存成 result_angle.jpg")