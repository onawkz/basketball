# 🏀 MediaPipe 投籃姿勢分析

用手機拍下投籃影片，再用 MediaPipe 偵測身體關節，自動找出每一次投籃，並計算手肘、膝蓋角度與出手時間。

> 高中資訊專題｜作者：李郡恩

![自動偵測投籃結果](shot1_shots.png)

*上圖：程式自動找出影片中的 3 次投籃（紅線為出手時間，淺紅色為下蹲到出手的過程）*

---

## 功能

| 狀態 | 功能 |
|---|---|
| ✅ 完成 | 偵測照片中的 33 個身體關節點 |
| ✅ 完成 | 計算手肘、膝蓋角度 |
| ✅ 完成 | 逐幀分析影片，輸出角度數據（CSV）與標註影片 |
| ✅ 完成 | 把角度與手腕高度畫成折線圖 |
| ✅ 完成 | 從長影片中自動找出每一次投籃 |
| 🔲 規劃中 | 偵測籃球位置與飛行軌跡 |
| 🔲 規劃中 | 判斷球是否進入籃框 |
| 🔲 規劃中 | 比較進球與沒進球的姿勢差異 |

---

## 檔案說明

```
basketball/
├── step1_photo.py               # 照片：畫出 33 個關節點
├── step2_angle.py               # 照片：計算手肘、膝蓋角度
├── step3_video.py               # 影片：逐幀計算角度 → CSV + 標註影片
├── step4_plot.py                # 把角度與手腕高度畫成折線圖
├── step5_detect_shots.py        # 自動找出每一次投籃
├── pose_landmarker_heavy.task   # MediaPipe 姿勢模型（Heavy 版）
└── README.md
```

影片檔（`.mp4`、`.mov`）太大，已設定在 `.gitignore` 中不上傳。

---

## 環境需求

- Windows（其他系統未測試）
- Python 3.9 – 3.12
- 套件：`mediapipe`、`opencv-python`（`matplotlib` 會隨 MediaPipe 一起安裝）

### 安裝

```
python -m pip install mediapipe opencv-python
```

測試是否安裝成功：

```
python -c "from mediapipe.tasks.python import vision; print('tasks OK')"
```

---

## 使用方法

1. 把投籃影片放進 `basketball` 資料夾，檔名用英文、不要有空格（例如 `shot2.mp4`）。
2. 依序修改每支程式開頭的「設定區」，再執行：

```
python step3_video.py           # 逐幀算角度，約 15 幀/秒
python step4_plot.py            # 畫出角度變化圖
python step5_detect_shots.py    # 自動找出每一球
```

3. 輸出檔案：

| 檔案 | 內容 |
|---|---|
| `影片名_pose.mp4` | 畫上關節連線與角度的影片 |
| `影片名_angles.csv` | 每一幀的關節角度、可見度、手腕高度 |
| `影片名_chart.png` | 角度與手腕高度折線圖 |
| `影片名_shots.csv` | 每一球的出手時間、下蹲角度、下蹲到出手時間 |
| `影片名_shots.png` | 標出每一球的圖 |

---

## 判斷投籃的方法

一次投籃要**同時符合兩個條件**才會被計入：

1. **投籃手的手腕高度出現高峰**，且超過門檻（預設 0.6）
2. **高峰前 0.2–0.8 秒內，膝蓋有明顯下蹲**（角度小於 135°）
