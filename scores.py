import pandas as pd
import json
import ast
import numpy as np

CSV_PATH = "data/attack_sessions4.csv"   # <- change if needed
TOP_N = 20                         # how many closest attackers to show

def parse_score_list(x):
    """
    Robustly parse attacker_scores which might be
    - a JSON array string like '[0.12, 0.05]'
    - a Python list string like "[0.12, 0.05]"
    - an actual list object (if pandas already parsed it)
    - empty / NaN
    Returns a list (possibly empty) or None on unparsable.
    """
    if pd.isna(x):
        return []
    if isinstance(x, list):
        return x
    if isinstance(x, (int, float)):
        # single numeric value stored; treat as single-element list
        return [float(x)]
    s = str(x).strip()
    if s == "":
        return []
    # Try JSON
    try:
        parsed = json.loads(s)
        # ensure it's a list
        if isinstance(parsed, list):
            return parsed
        # sometimes attacker_scores may be {"scores": [...]}
        if isinstance(parsed, dict):
            # try to find a value that looks like a list
            for v in parsed.values():
                if isinstance(v, list):
                    return v
            return []
    except Exception:
        pass
    # Try literal_eval (handles python-like lists)
    try:
        parsed = ast.literal_eval(s)
        if isinstance(parsed, list):
            return parsed
        if isinstance(parsed, (int, float)):
            return [float(parsed)]
    except Exception:
        pass
    # Fallback: attempt to extract floats from string
    try:
        floats = [float(tok) for tok in s.replace(",", " ").split() if any(c.isdigit() for c in tok)]
        return floats
    except Exception:
        return []

# Load CSV
df = pd.read_csv(CSV_PATH, low_memory=False)

# Parse attacker_scores -> list, take first element as best attacker for that session
df["attacker_scores_list"] = df["attacker_scores"].apply(parse_score_list)

# best attacker score for the session = first element of the list (if present)
def first_or_nan(lst):
    if isinstance(lst, list) and len(lst) > 0:
        try:
            return float(lst[0])
        except Exception:
            return np.nan
    return np.nan

df["best_attacker_score"] = df["attacker_scores_list"].apply(first_or_nan)

# Basic stats about best_attacker_score
stats = df["best_attacker_score"].describe(percentiles=[0.5, 0.75, 0.9, 0.99]).to_dict()
print("Summary stats for best_attacker_score:")
for k, v in stats.items():
    print(f"  {k}: {v}")

# Global maximum (closest attacker overall)
max_score = df["best_attacker_score"].max()
print(f"\nMaximum best_attacker_score found: {max_score}")

# Sessions that achieved the maximum (could be multiple)
max_rows = df[df["best_attacker_score"] == max_score].copy()
if not max_rows.empty:
    # show a subset of useful columns for context
    cols = [
        "id", "attack_type", "scenario", "learn_rule", "attacker_count",
        "network_size", "l", "h", "start_time", "end_time", "session_status",
        "best_attacker_score", "attacker_scores_list"
    ]
    cols_present = [c for c in cols if c in max_rows.columns]
    print("\nSession(s) with max best attacker score:")
    print(max_rows[cols_present].to_string(index=False))
else:
    print("No sessions with a numeric best_attacker_score were found.")

# Top-N closest attackers sorted descending
topn = df.sort_values("best_attacker_score", ascending=False).head(TOP_N)
print(f"\nTop {TOP_N} sessions by best_attacker_score:")
cols_present = [c for c in [
    "id", "attack_type", "scenario", "learn_rule", "attacker_count",
    "network_size", "l", "h", "start_time", "end_time", "session_status",
    "best_attacker_score"
] if c in topn.columns]
print(topn[cols_present].to_string(index=False))

# Optional: per-attack_type maxima
if "attack_type" in df.columns:
    print("\nMax best_attacker_score by attack_type:")
    print(df.groupby("attack_type")["best_attacker_score"].max().sort_values(ascending=False).to_string())

# Save results to CSV for further inspection
# df.sort_values("best_attacker_score", ascending=False).to_csv("attack_sessions_best_attacker_scores_sorted.csv", index=False)
# print("\nSaved sorted results to attack_sessions_best_attacker_scores_sorted.csv")
