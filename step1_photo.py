import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# ① 載入模型（照片模式）
options = vision.PoseLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path="pose_landmarker_heavy.task"),
    running_mode=vision.RunningMode.IMAGE)
landmarker = vision.PoseLandmarker.create_from_options(options)

# ② 讀取照片
frame = cv2.imread("test.jpg")
h, w = frame.shape[:2]
rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)

# ③ 偵測姿勢
result = landmarker.detect(image)

# ④ 畫出關節點
if result.pose_landmarks:
    lm = result.pose_landmarks[0]          # 第一個人
    print("找到", len(lm), "個關節點")
    for i, p in enumerate(lm):
        x, y = int(p.x * w), int(p.y * h)
        cv2.circle(frame, (x, y), 5, (0, 255, 0), -1)
        cv2.putText(frame, str(i), (x + 5, y - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 255), 1)
    print("右手肘(14)：x =", round(lm[14].x, 3), " y =", round(lm[14].y, 3))
else:
    print("照片裡沒有偵測到人")

# ⑤ 存檔
cv2.imwrite("result.jpg", frame)
print("已存成 result.jpg")