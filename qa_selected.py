import pathlib
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.signal import find_peaks

ROOT = pathlib.Path("../FieldStudy")
PREP = pathlib.Path("01_preparation")
QA = PREP / "qa_plots"; QA.mkdir(parents=True, exist_ok=True)

def read_mot(path):
    in_deg, skip = None, None
    with open(path) as f:
        for i, line in enumerate(f):
            if line.lower().startswith("indegrees"):
                in_deg = line.strip().split("=")[-1]
            if "endheader" in line.lower():
                skip = i + 1
                break
    return pd.read_csv(path, sep=r"\s+", skiprows=skip), in_deg

sel = pd.read_csv(PREP / "selected_subjects.csv")
rows = []
for _, r in sel.iterrows():
    for act, fname in [("Natural", r.natural_file), ("Asym", r.asym_file)]:
        path = ROOT / f"subject{r.subject}" / "OpenSimData" / "IK" / fname
        rec = {"subject": r.subject, "activity": act, "file": fname, "flag": ""}
        try:
            df, in_deg = read_mot(path)
            t, rk, lk = df["time"].values, df["knee_angle_r"].values, df["knee_angle_l"].values
            fs = 1 / np.median(np.diff(t))
            peaks, _ = find_peaks((rk + lk) / 2, height=40, prominence=30, distance=int(0.8 * fs))
            rec.update({"rows": len(df), "duration_s": round(t[-1] - t[0], 1), "fs_hz": round(fs, 1),
                        "in_degrees": in_deg, "n_reps": len(peaks),
                        "max_r": round(rk.max(), 1), "max_l": round(lk.max(), 1)})
            flags = []
            if in_deg != "yes": flags.append("units?")
            if len(peaks) < 3: flags.append("few reps")
            if len(peaks) > 8: flags.append("many reps")
            rec["flag"] = ";".join(flags)
            plt.figure(figsize=(7, 3.5))
            plt.plot(t, rk, label="knee_angle_r"); plt.plot(t, lk, label="knee_angle_l")
            plt.plot(t[peaks], rk[peaks], "v"); plt.plot(t[peaks], lk[peaks], "^")
            plt.title(f"subject{r.subject} {act} [{fname}]  reps found: {len(peaks)}", fontsize=9)
            plt.xlabel("time (s)"); plt.ylabel("knee flexion (deg)"); plt.legend()
            plt.tight_layout(); plt.savefig(QA / f"subject{r.subject}_{act}.png", dpi=120); plt.close()
        except Exception as e:
            rec["flag"] = f"ERROR: {type(e).__name__}: {e}"
        rows.append(rec)

qa = pd.DataFrame(rows)
qa.to_csv(PREP / "qa_summary.csv", index=False)
print(qa.to_string(index=False))
print("\nTrials with flags:", int((qa.flag != "").sum()), "of", len(qa))