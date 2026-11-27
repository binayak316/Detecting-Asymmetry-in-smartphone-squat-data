import pathlib, re
import pandas as pd

ROOT = pathlib.Path("../FieldStudy")
N_TOTAL = 100
OUT = pathlib.Path("01_preparation"); OUT.mkdir(exist_ok=True)

rows = []
for sdir in sorted(ROOT.glob("subject*"), key=lambda p: int(re.sub(r"\D", "", p.name))):
    sid = int(re.sub(r"\D", "", sdir.name))
    ik = sdir / "OpenSimData" / "IK"
    for f in (sorted(ik.glob("*.mot")) if ik.exists() else []):
        activity = "Asym" if "asym" in f.name.lower() else "Squat"
        rows.append({"subject": sid, "file": f.name, "activity": activity})

inv = pd.DataFrame(rows)
inv.to_csv(OUT / "file_inventory.csv", index=False)

counts = (inv.groupby(["subject", "activity"]).size().unstack(fill_value=0)
          .reindex(index=range(N_TOTAL), fill_value=0)
          .reindex(columns=["Squat", "Asym"], fill_value=0))
ok = counts[(counts.Squat == 1) & (counts.Asym == 1)]
bad = counts.drop(ok.index)

print("subjects with exactly 1 squat file AND 1 asym file:", len(ok))
print("subjects needing a manual look:", len(bad))
for sid in bad.index:
    print(f"\nsubject{sid}: Squat={bad.loc[sid,'Squat']}, Asym={bad.loc[sid,'Asym']}")
    print("   files:", inv.loc[inv.subject == sid, "file"].tolist())
counts.assign(ok=(counts.Squat == 1) & (counts.Asym == 1)).to_csv(OUT / "subject_check.csv")




#what exactly this code is doing ? ask with gpt