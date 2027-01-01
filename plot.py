"""Draw the calendar and the results of the outlook for the README."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
PLUM, GREY = "#5b2c59", "#c9bfcb"

results = pd.read_csv(ROOT / "models" / "results.csv")
fig, axes = plt.subplots(1, 2, figsize=(11, 3.2), layout="constrained")
for ax, weeks, title in zip(axes, (1, 4), ("One week later", "Four weeks later (used in the app)")):
    part = results[results["weeks"] == weeks]
    bars = ax.barh(part["model"], part["mape"], color=[PLUM if name == "Ridge regression" else GREY for name in part["model"]])
    ax.bar_label(bars, fmt="%.1f%%", padding=3)
    ax.invert_yaxis()
    ax.set(title=title, xlabel="Average error (MAPE, %)", xlim=(0, 1.18 * part["mape"].max()))
    ax.spines[["top", "right"]].set_visible(False)
(ROOT / "docs").mkdir(exist_ok=True)
fig.savefig(ROOT / "docs" / "results.png", dpi=130)
