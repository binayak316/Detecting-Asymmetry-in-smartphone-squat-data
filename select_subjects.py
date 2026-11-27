import random, pathlib
import pandas as pd

OUT = pathlib.Path("01_preparation")
SEED = 42
N = 20

inv = pd.read_csv(OUT / "file_inventory.csv")
counts = inv.groupby(["subject", "activity"]).size().unstack(fill_value=0)
eligible = sorted(counts[(counts["Squat"] == 1) & (counts["Asym"] == 1)].index.tolist())
print("eligible subjects:", len(eligible))

random.seed(SEED)
chosen = sorted(random.sample(eligible, N))
print("chosen (seed", SEED, "):", chosen)

sel = inv[inv.subject.isin(chosen)].pivot(index="subject", columns="activity", values="file")
sel = sel.rename(columns={"Squat": "natural_file", "Asym": "asym_file"}).reset_index()
sel.to_csv(OUT / "selected_subjects.csv", index=False)
print(sel.to_string(index=False))