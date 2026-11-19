import cv2, math, csv, time
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# ===== 設定區：只要改這裡 =====
VIDEO_IN  = "shot1.mp4"                    # 你的影片檔名
VIDEO_OUT = "shot1_pose.mp4"               # 畫好線的影片
CSV_OUT   = "shot1_angles.csv"             # 每一幀的數據
MODEL     = "pose_landmarker_heavy.task"   # 想先快速測試可換成 lite
# =============================

options = vision.PoseLandmarkerOptions(
    base_options=python.BaseOptions(model_asset_path=MODEL),
    running_mode=vision.RunningMode.VIDEO)
landmarker = vision.PoseLandmarker.create_from_options(options)

def get_angle(a, b, c):
    ang = math.degrees(math.atan2(c[1]-b[1], c[0]-b[0]) -
                       math.atan2(a[1]-b[1], a[0]-b[0]))
    ang = abs(ang)
    return 360 - ang if ang > 180 else ang

JOINTS = {
    "R_elbow": (12, 14, 16),
    "L_elbow": (11, 13, 15),
    "R_knee":  (24, 26, 28),
    "L_knee":  (23, 25, 27),
}

cap = cv2.VideoCapture(VIDEO_IN)
if not cap.isOpened():
    raise SystemExit(f"打不開影片：{VIDEO_IN}，請檢查檔名")

fps   = cap.get(cv2.CAP_PROP_FPS) or 30
w     = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
h     = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
print(f"影片：{w}x{h}，{fps:.0f} fps，共 {total} 幀（約 {total/fps:.1f} 秒）")

writer = cv2.VideoWriter(VIDEO_OUT, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
start = time.time()

with open(CSV_OUT, "w", newline="", encoding="utf-8-sig") as f:
    out = csv.writer(f)
    header = ["frame", "time_s"]
    for name in JOINTS:
        header += [name, name + "_vis"]
    header += ["R_wrist_y", "L_wrist_y"]
    out.writerow(header)

    frame_no = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break

        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        ts_ms = int(frame_no * 1000 / fps)
        result = landmarker.detect_for_video(image, ts_ms)

        row = [frame_no, round(ts_ms / 1000, 3)]
        if result.pose_landmarks:
            lm = result.pose_landmarks[0]
            pt = lambda i: (int(lm[i].x * w), int(lm[i].y * h))
            for name, (a, b, c) in JOINTS.items():
                angle = get_angle(pt(a), pt(b), pt(c))
                vis = min(lm[a].visibility, lm[b].visibility, lm[c].visibility)
                row += [round(angle, 1), round(vis, 2)]
                cv2.line(frame, pt(a), pt(b), (0, 255, 0), 3)
                cv2.line(frame, pt(b), pt(c), (0, 255, 0), 3)
                cv2.putText(frame, f"{angle:.0f}", (pt(b)[0] + 8, pt(b)[1]),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            row += [round(lm[16].y, 3), round(lm[15].y, 3)]
        else:
            row += [""] * (len(JOINTS) * 2 + 2)

        out.writerow(row)
        writer.write(frame)
        frame_no += 1

        if frame_no % 100 == 0:
            print(f"  進度 {frame_no}/{total} 幀（{frame_no/total*100:.0f}%）")

cap.release()
writer.release()
print(f"完成！處理 {frame_no} 幀，花了 {time.time()-start:.0f} 秒")
print(f"輸出：{VIDEO_OUT}、{CSV_OUT}")