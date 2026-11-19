import csv
import matplotlib.pyplot as plt

# ===== 設定區 =====
CSV_IN  = "shot1_angles.csv"
PNG_OUT = "shot1_chart.png"
SIDE    = "L"          # 投籃手：右手 R，左手 L
MIN_VIS = 0.5          # 可見度低於這個值的點不採用
SMOOTH  = 5            # 平滑程度：前後各取幾幀平均（0 = 不平滑）
# ==================

plt.rcParams["font.family"] = "Microsoft JhengHei"   # Windows 中文字型
plt.rcParams["axes.unicode_minus"] = False

def to_num(v):
    return float(v) if v not in ("", None) else None

t, elbow, knee, wrist = [], [], [], []
with open(CSV_IN, encoding="utf-8-sig") as f:
    for r in csv.DictReader(f):
        t.append(float(r["time_s"]))
        e, ev = to_num(r[f"{SIDE}_elbow"]), to_num(r[f"{SIDE}_elbow_vis"])
        k, kv = to_num(r[f"{SIDE}_knee"]),  to_num(r[f"{SIDE}_knee_vis"])
        wy = to_num(r[f"{SIDE}_wrist_y"])
        elbow.append(e if e is not None and ev >= MIN_VIS else None)
        knee.append(k if k is not None and kv >= MIN_VIS else None)
        wrist.append(1 - wy if wy is not None else None)   # 轉成「越大越高」

def smooth(values, n):
    """移動平均：每個點取前後 n 幀的平均，忽略空值"""
    if n == 0:
        return values
    out = []
    for i in range(len(values)):
        win = [v for v in values[max(0, i-n): i+n+1] if v is not None]
        out.append(sum(win) / len(win) if win and values[i] is not None else None)
    return out

elbow_s, knee_s, wrist_s = smooth(elbow, SMOOTH), smooth(knee, SMOOTH), smooth(wrist, SMOOTH)

fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 7), sharex=True)

ax1.plot(t, elbow_s, label="手肘角度", color="tab:blue")
ax1.plot(t, knee_s,  label="膝蓋角度", color="tab:orange")
ax1.set_ylabel("角度（度）")
ax1.set_title(f"投籃動作分析：{CSV_IN}")
ax1.legend()
ax1.grid(alpha=0.3)

ax2.plot(t, wrist_s, label="手腕高度", color="tab:green")
ax2.set_ylabel("高度（越大越高）")
ax2.set_xlabel("時間（秒）")
ax2.legend()
ax2.grid(alpha=0.3)

plt.tight_layout()
plt.savefig(PNG_OUT, dpi=150)
print(f"已存成 {PNG_OUT}")
plt.show()