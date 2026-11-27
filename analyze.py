import pathlib
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from scipy.signal import find_peaks

ROOT = pathlib.Path("../FieldStudy")
PREP = pathlib.Path("01_preparation")
OUT = pathlib.Path("03_AI_supported"); (OUT / "figures").mkdir(parents=True, exist_ok=True)

# ---------- settings you must describe in your methods ----------
PEAK_HEIGHT = 40        # minimum knee flexion (deg) for a squat peak
PEAK_PROMINENCE = 30    # how far a peak must stand above its surroundings (deg)
MIN_GAP_S = 0.8         # minimum time between two squat peaks (s)

def read_mot(path):
    skip = None
    with open(path) as f:
        for i, line in enumerate(f):
            if "endheader" in line.lower():
                skip = i + 1
                break
    return pd.read_csv(path, sep=r"\s+", skiprows=skip)

sel = pd.read_csv(PREP / "selected_subjects.csv")
trial_rows, rep_rows = [], []
for _, r in sel.iterrows():
    for act, fname in [("Natural", r.natural_file), ("Asym", r.asym_file)]:
        df = read_mot(ROOT / f"subject{r.subject}" / "OpenSimData" / "IK" / fname)
        t, rk, lk = df["time"].values, df["knee_angle_r"].values, df["knee_angle_l"].values
        fs = 1 / np.median(np.diff(t))
        peaks, _ = find_peaks((rk + lk) / 2, height=PEAK_HEIGHT, prominence=PEAK_PROMINENCE,
                              distance=int(MIN_GAP_S * fs))
        pr, pl = rk.max(), lk.max()
        trial_rows.append({
            "subject": r.subject, "activity": act, "file": fname,
            "n_reps_code": len(peaks), "fs_hz": round(fs, 1), "duration_s": round(t[-1] - t[0], 1),
            "peak_r": pr, "peak_l": pl, "diff_L_minus_R": pl - pr, "abs_diff": abs(pl - pr),
            "symmetry_pct": 100 * min(pr, pl) / max(pr, pl),
            "rom_r": rk.max() - rk.min(), "rom_l": lk.max() - lk.min()})
        for k, p in enumerate(peaks, start=1):
            rep_rows.append({"subject": r.subject, "activity": act, "rep": k,
                             "peak_r": rk[p], "peak_l": lk[p], "abs_diff": abs(lk[p] - rk[p]),
                             "symmetry_pct": 100 * min(rk[p], lk[p]) / max(rk[p], lk[p])})

trials = pd.DataFrame(trial_rows)
reps = pd.DataFrame(rep_rows)
trials.to_csv(OUT / "trial_metrics.csv", index=False)
reps.to_csv(OUT / "rep_metrics.csv", index=False)

# ---------- descriptive statistics by activity ----------
measures = ["peak_r", "peak_l", "abs_diff", "symmetry_pct", "rom_r", "rom_l", "n_reps_code"]
desc = trials.groupby("activity")[measures].agg(["mean", "std", "min", "max"]).round(2)
desc.to_csv(OUT / "descriptives_by_activity.csv")
print("\nDESCRIPTIVES (trial level)\n", desc.T.to_string())

# ---------- paired comparison: Asym minus Natural, one pair per subject ----------
def paired(measure):
    w = trials.pivot(index="subject", columns="activity", values=measure).dropna()
    d = w["Asym"] - w["Natural"]
    n = len(d)
    sd = d.std(ddof=1)
    se = sd / np.sqrt(n)
    tcrit = stats.t.ppf(0.975, n - 1)
    t_stat, p_t = stats.ttest_rel(w["Asym"], w["Natural"])
    shapiro_p = stats.shapiro(d)[1] if n >= 3 else np.nan
    try:
        w_stat, p_w = stats.wilcoxon(d)
    except ValueError:
        w_stat, p_w = np.nan, np.nan
    return {"measure": measure, "n_pairs": n,
            "mean_natural": w["Natural"].mean(), "sd_natural": w["Natural"].std(ddof=1),
            "mean_asym": w["Asym"].mean(), "sd_asym": w["Asym"].std(ddof=1),
            "mean_diff_asym_minus_nat": d.mean(), "sd_diff": sd,
            "ci95_low": d.mean() - tcrit * se, "ci95_high": d.mean() + tcrit * se,
            "t": t_stat, "p_paired_t": p_t, "cohens_dz": d.mean() / sd if sd > 0 else np.nan,
            "shapiro_p_of_differences": shapiro_p, "wilcoxon_p": p_w}

pstats = pd.DataFrame([paired(m) for m in ["abs_diff", "symmetry_pct", "peak_r", "peak_l"]]).round(6)
pstats.to_csv(OUT / "paired_stats.csv", index=False)
print("\nPAIRED STATISTICS (Asym minus Natural)\n", pstats.T.to_string())

# ---------- figures ----------
plt.figure(figsize=(5, 4))
data = [trials.loc[trials.activity == a, "symmetry_pct"] for a in ["Natural", "Asym"]]
plt.boxplot(data)
plt.xticks([1, 2], ["Natural", "Asymmetric"])
plt.ylabel("Symmetry (%)"); plt.title("Peak knee flexion symmetry (trial level)")
plt.tight_layout(); plt.savefig(OUT / "figures" / "boxplot_symmetry.png", dpi=150); plt.close()

w = trials.pivot(index="subject", columns="activity", values="abs_diff")
plt.figure(figsize=(5, 4))
for _, row in w.iterrows():
    plt.plot([0, 1], [row["Natural"], row["Asym"]], marker="o", color="grey", alpha=0.7)
plt.xticks([0, 1], ["Natural", "Asymmetric"]); plt.ylabel("|Left - Right| peak flexion (deg)")
plt.title("Between-leg difference per subject"); plt.tight_layout()
plt.savefig(OUT / "figures" / "paired_abs_diff.png", dpi=150); plt.close()

# ---------- table to paste into ChatGPT / Claude (summary numbers only) ----------
cols = ["subject", "activity", "n_reps_code", "peak_r", "peak_l", "diff_L_minus_R",
        "abs_diff", "symmetry_pct", "rom_r", "rom_l"]
(OUT / "table_for_AI.csv").write_text(trials[cols].round(2).to_csv(index=False))

flag = trials[(trials.n_reps_code < 3) | (trials.n_reps_code > 8)]
print("\nTrials with fewer than 3 or more than 8 repetitions found (check plots):")
print(flag[["subject", "activity", "file", "n_reps_code"]].to_string(index=False))
print("\nSaved to", OUT)