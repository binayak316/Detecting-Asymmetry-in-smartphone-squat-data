"""Step: convert the 40 selected OpenCap IK files (.mot) to simple CSV files for Excel.
Run from Research_Method:  python convert_selected.py
Reads : 01_preparation/selected_subjects.csv  and  ../FieldStudy/subject<N>/OpenSimData/IK/<file>
Writes: 02_manual_excel/csv_for_excel/S<N>_Nat.csv and S<N>_Asy.csv (time, knee_angle_r, knee_angle_l)
        01_preparation/csv_conversion_log.csv
"""
import pathlib
import pandas as pd

ROOT = pathlib.Path("../FieldStudy")
PREP = pathlib.Path("01_preparation")
OUT = pathlib.Path("02_manual_excel") / "csv_for_excel"
OUT.mkdir(parents=True, exist_ok=True)


def read_mot(path):
    skip = None
    with open(path) as f:
        for i, line in enumerate(f):
            if "endheader" in line.lower():
                skip = i + 1
                break
    if skip is None:
        raise ValueError(f"no 'endheader' line found in {path}")
    return pd.read_csv(path, sep=r"\s+", skiprows=skip)


sel = pd.read_csv(PREP / "selected_subjects.csv")
log = []
for _, r in sel.iterrows():
    for label, fname in [("Nat", r.natural_file), ("Asy", r.asym_file)]:
        src = ROOT / f"subject{r.subject}" / "OpenSimData" / "IK" / fname
        df = read_mot(src)[["time", "knee_angle_r", "knee_angle_l"]]
        dst = OUT / f"S{r.subject}_{label}.csv"
        df.to_csv(dst, index=False)
        log.append({"subject": r.subject, "activity": label, "source_file": fname,
                    "csv_file": dst.name, "rows": len(df)})

pd.DataFrame(log).to_csv(PREP / "csv_conversion_log.csv", index=False)
print("CSV files written:", len(log), "->", OUT)
print("total rows (time points):", sum(x["rows"] for x in log))
