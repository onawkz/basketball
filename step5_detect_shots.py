import csv
import matplotlib.pyplot as plt

# ===== 設定區 =====
CSV_IN      = "shot1_angles.csv"
SHOTS_OUT   = "shot1_shots.csv"
PNG_OUT     = "shot1_shots.png"
WRIST_SIDE  = "R"     # 投籃手（判斷出手）
KNEE_SIDE   = "L"     # 用面向鏡頭那一側的膝蓋（判斷下蹲）
WRIST_MIN   = 0.60    # 手腕高度要超過這個值才算高峰
KNEE_MAX    = 135     # 出手前膝蓋要彎到小於這個角度
SQUAT_FROM  = 0.8     # 在出手前幾秒內找下蹲（最早）
SQUAT_TO    = 0.2     # 在出手前幾秒內找下蹲（最晚）
MIN_GAP     = 1.5     # 兩球之間至少相隔幾秒
KNEE_VIS    = 0.3     # 膝蓋可見度門檻
SMOOTH      = 5
# ==================

plt.rcParams["font.family"] = "Microsoft JhengHei"
plt.rcParams["axes.unicode_minus"] = False

def num(v):
    return float(v) if v not in ("", None) else None

# ---------- 讀取數據 ----------
rows = list(csv.DictReader(open(CSV_IN, encoding="utf-8-sig")))
t     = [float(r["time_s"]) for r in rows]
wrist = [1 - num(r[f"{WRIST_SIDE}_wrist_y"]) if num(r[f"{WRIST_SIDE}_wrist_y"]) is not None else None for r in rows]
knee  = [num(r[f"{KNEE_SIDE}_knee"]) if num(r[f"{KNEE_SIDE}_knee_vis"]) not in (None,) and num(r[f"{KNEE_SIDE}_knee_vis"]) >= KNEE_VIS else None for r in rows]
elbow = [num(r[f"{WRIST_SIDE}_elbow"]) for r in rows]
elbow_vis = [num(r[f"{WRIST_SIDE}_elbow_vis"]) for r in rows]

def smooth(values, n):
    out = []
    for i in range(len(values)):
        win = [v for v in values[max(0, i-n): i+n+1] if v is not None]
        out.append(sum(win) / len(win) if win and values[i] is not None else None)
    return out

wrist_s, knee_s = smooth(wrist, SMOOTH), smooth(knee, SMOOTH)
fps = (len(t) - 1) / (t[-1] - t[0])

# ---------- 1. 找手腕高峰 ----------
half = int(0.5 * fps)   # 前後 0.5 秒內最高的點才算高峰
peaks = []
for i, v in enumerate(wrist_s):
    if v is None or v < WRIST_MIN:
        continue
    win = [x for x in wrist_s[max(0, i-half): i+half+1] if x is not None]
    if v == max(win) and (not peaks or t[i] - t[peaks[-1]] >= MIN_GAP):
        peaks.append(i)

# ---------- 2. 檢查高峰前有沒有下蹲 ----------
shots = []
for p in peaks:
    idx = [i for i in range(len(t))
           if t[p] - SQUAT_FROM <= t[i] <= t[p] - SQUAT_TO and knee_s[i] is not None]
    if not idx:
        print(f"  {t[p]:.2f} 秒：有手腕高峰，但這段沒有膝蓋數據 → 略過")
        continue
    k = min(idx, key=lambda i: knee_s[i])
    if knee_s[k] > KNEE_MAX:
        print(f"  {t[p]:.2f} 秒：有手腕高峰，但膝蓋只彎到 {knee_s[k]:.0f}° → 不算投籃")
        continue
    shots.append({
        "shot": len(shots) + 1,
        "release_s": round(t[p], 2),
        "wrist_height": round(wrist_s[p], 3),
        "squat_s": round(t[k], 2),
        "knee_min": round(knee_s[k], 1),
        "squat_to_release_s": round(t[p] - t[k], 2),
        "elbow_at_release": elbow[p],
        "elbow_vis": elbow_vis[p],
    })

# ---------- 3. 輸出結果 ----------
print(f"\n找到 {len(shots)} 次投籃：")
for s in shots:
    note = "" if (s["elbow_vis"] or 0) >= 0.5 else "（手肘可見度低，僅供參考）"
    print(f"  第 {s['shot']} 球：出手 {s['release_s']} 秒｜下蹲最低 {s['knee_min']}°"
          f"（{s['squat_s']} 秒）｜下蹲到出手 {s['squat_to_release_s']} 秒"
          f"｜出手時手肘 {s['elbow_at_release']}° {note}")

if shots:
    with open(SHOTS_OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=shots[0].keys())
        w.writeheader()
        w.writerows(shots)
    print(f"已存成 {SHOTS_OUT}")

# ---------- 4. 畫圖標出每一球 ----------
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
ax1.plot(t, knee_s, color="tab:orange", label=f"膝蓋角度（{KNEE_SIDE}）")
ax1.axhline(KNEE_MAX, color="gray", ls=":", label=f"下蹲門檻 {KNEE_MAX}°")
ax1.set_ylabel("角度（度）")
ax2.plot(t, wrist_s, color="tab:green", label=f"手腕高度（{WRIST_SIDE}）")
ax2.axhline(WRIST_MIN, color="gray", ls=":", label=f"高峰門檻 {WRIST_MIN}")
ax2.set_ylabel("高度（越大越高）")
ax2.set_xlabel("時間（秒）")
for s in shots:
    for ax in (ax1, ax2):
        ax.axvline(s["release_s"], color="red", alpha=0.6)
        ax.axvspan(s["squat_s"], s["release_s"], color="red", alpha=0.1)
    ax2.text(s["release_s"], WRIST_MIN + 0.12, f"第{s['shot']}球", color="red", ha="center")
for ax in (ax1, ax2):
    ax.legend(loc="lower right")
    ax.grid(alpha=0.3)
ax1.set_title(f"自動偵測投籃：找到 {len(shots)} 球")
plt.tight_layout()
plt.savefig(PNG_OUT, dpi=150)
plt.show()