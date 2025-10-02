import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

CSV_PATH = "data/attack_sessions4.csv"   # <- change if needed

# Load CSV
df = pd.read_csv(CSV_PATH, low_memory=False)

img_dir = "./graphs"

# Normalize session_status string and attack_type
df["session_status"] = df["session_status"].astype(str).str.strip().str.upper()
df["attack_type"] = df["attack_type"].astype(str).str.strip().str.upper()

# Filter successful attacks
success_df = df[df["session_status"] == "ATTACK_SUCCESS"].copy()

if success_df.empty:
    raise SystemExit("No rows with session_status == 'ATTACK_SUCCESS' found.")

# 1) Pie chart: raw counts of successful attacks by type
success_counts = success_df["attack_type"].value_counts().sort_index()
print("Successful attacks (counts) by type:\n", success_counts.to_string())

plt.figure(figsize=(6,6))
success_counts.plot.pie(
    autopct="%1.1f%%",
    startangle=90,
    counterclock=False
)
plt.title("Successful Attacks — counts by attack_type")
plt.ylabel("")  # hide ylabel
plt.tight_layout()
plt.savefig(f"{img_dir}/success_counts_by_attack_type_pie.png", dpi=150)
plt.show()

# 2) Pie chart: success rate per attack type (successes / total attempts)
total_counts = df["attack_type"].value_counts().sort_index()
# Align indexes
attack_types = sorted(set(total_counts.index).union(set(success_counts.index)))
total_counts = total_counts.reindex(attack_types, fill_value=0)
success_counts = success_counts.reindex(attack_types, fill_value=0)

# avoid division by zero
success_rate = (success_counts / total_counts).fillna(0)

print("\nTotal attempts by attack_type:\n", total_counts.to_string())
print("\nSuccess counts by attack_type (aligned):\n", success_counts.to_string())
print("\nSuccess rate by attack_type:\n", success_rate.to_string())

# Plot success rates as a pie chart.
# Note: a pie of raw rates is semantically "share of total rate mass", 
# matplotlib will normalize the data to plot; label includes actual rate.
labels = [
    f"{atype}\n{success_counts.loc[atype]}/{total_counts.loc[atype]} ({success_rate.loc[atype]*100:.1f}%)"
    for atype in attack_types
]
plt.figure(figsize=(6,6))
plt.pie(success_rate.values, labels=labels, autopct=None, startangle=90, counterclock=False)
plt.title("Success Rate per Attack Type (successes / attempts)")
plt.tight_layout()
plt.savefig(f"{img_dir}/success_rate_by_attack_type_pie.png", dpi=150)
plt.show()

# 3) When did attackers succeed? Analyze stimulate_iterations for successful rows
# Ensure stimulate_iterations is numeric
if "stimulate_iterations" not in success_df.columns:
    raise SystemExit("Column 'stimulate_iterations' not found in data.")

success_df["stimulate_iterations"] = pd.to_numeric(success_df["stimulate_iterations"], errors="coerce")
stim = success_df["stimulate_iterations"].dropna().astype(int)

if stim.empty:
    raise SystemExit("No numeric stimulate_iterations values found among successful rows.")

unique_vals = stim.unique()
print("\nStimulate iterations stats for successful attacks:")
print(stim.describe())

# Choose visualization strategy:
plt.figure(figsize=(8,5))
if len(unique_vals) <= 50:
    # show counts per exact stimulate_iterations value (bar)
    counts_by_stim = stim.value_counts().sort_index()
    counts_by_stim.plot(kind="bar")
    plt.xlabel("stimulate_iterations")
    plt.ylabel("Successful attack count")
    plt.title("Successful attacks by stimulate_iterations (exact counts)")
else:
    # many unique values -> histogram with bins
    bins = min(40, int(np.sqrt(len(stim))))
    plt.hist(stim, bins=bins)
    plt.xlabel("stimulate_iterations")
    plt.ylabel("Number of successful attacks")
    plt.title("Histogram of stimulate_iterations for successful attacks")

plt.tight_layout()
plt.savefig(f"{img_dir}/successful_attacks_stimulate_iterations.png", dpi=150)
plt.show()
