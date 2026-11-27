import pandas as pd
import matplotlib.pyplot as plt

def read_mot(path):
    with open(path) as f:
        for i, line in enumerate(f):
            if "endheader" in line.lower():
                skip = i + 1
                break
    return pd.read_csv(path, sep=r"\s+", skiprows=skip)

p = "../FieldStudy/subject0/OpenSimData/IK/Squats_0.mot"   # adjust path
df = read_mot(p)
print(df.columns.tolist())
print(df[["time", "knee_angle_r", "knee_angle_l"]].describe())

df.plot(x="time", y=["knee_angle_r", "knee_angle_l"])
plt.show()