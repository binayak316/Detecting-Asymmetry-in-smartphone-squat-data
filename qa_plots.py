from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

# Resolve paths from this script so it works regardless of the current directory.
PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR.parent / "FieldStudy"
OUT_DIR = PROJECT_DIR / "01_preparation" / "qa_plots"
OUT_DIR.mkdir(parents=True, exist_ok=True)

sel = pd.read_csv(PROJECT_DIR / "01_preparation" / "selected_subjects.csv")

def read_mot(filepath):
    with open(filepath, "r") as f:
        lines = f.readlines()
    header_idx = next(i for i, line in enumerate(lines) if line.strip().startswith("endheader")) + 1
    return pd.read_csv(filepath, sep=r"\s+", skiprows=header_idx)

# Check a mix of standard and odd filenames
check_subjects = [3, 12, 28, 36, 55, 78]

for subj in check_subjects:
    row = sel[sel["subject"] == subj].iloc[0]
    nat_path = DATA_DIR / f"subject{subj}" / "OpenSimData" / "IK" / row["natural_file"]
    asym_path = DATA_DIR / f"subject{subj}" / "OpenSimData" / "IK" / row["asym_file"]
    
    df_nat = read_mot(nat_path)
    df_asym = read_mot(asym_path)
    
    if subj == check_subjects[0]:
        print("Columns in .mot file:", list(df_nat.columns))
        print(f"Subject {subj} Natural Knee R min/max:", df_nat["knee_angle_r"].min(), df_nat["knee_angle_r"].max())

    fig, axes = plt.subplots(1, 2, figsize=(12, 4), sharey=True)
    
    # Natural plot
    axes[0].plot(df_nat["time"], df_nat["knee_angle_r"], label="Right Knee")
    axes[0].plot(df_nat["time"], df_nat["knee_angle_l"], label="Left Knee", linestyle="--")
    axes[0].set_title(f"Subject {subj} - Natural ({row['natural_file']})")
    axes[0].set_xlabel("Time (s)")
    axes[0].set_ylabel("Knee Angle (deg)")
    axes[0].legend()
    
    # Asymmetric plot
    axes[1].plot(df_asym["time"], df_asym["knee_angle_r"], label="Right Knee")
    axes[1].plot(df_asym["time"], df_asym["knee_angle_l"], label="Left Knee", linestyle="--")
    axes[1].set_title(f"Subject {subj} - Asym ({row['asym_file']})")
    axes[1].set_xlabel("Time (s)")
    axes[1].legend()
    
    plt.tight_layout()
    plt.savefig(OUT_DIR / f"sub{subj}_qa.png", dpi=150)
    plt.close()

print(f"Saved QA plots to {OUT_DIR}")
