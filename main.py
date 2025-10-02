import base64
import json
import pandas as pd
import matplotlib.pyplot as plt

def decode_jsonb(value):
    # Decode Base64 to bytes
    json_bytes = base64.b64decode(value)
    # Convert bytes to Python object
    return json.loads(json_bytes)


# Load CSV
df = pd.read_csv("data/attack_sessions3.csv")

# ✅ Make sure timestamps are parsed as datetimes
df["start_time"] = pd.to_datetime(df["start_time"])
df["end_time"] = pd.to_datetime(df["end_time"])

# ✅ Define success metric (depends on how session_status is encoded)
# Let's assume "SUCCESS" means attack worked
df["success"] = df["session_status"].eq("ATTACK_SUCCESS").astype(int)

# Quick sanity check
print(df["attack_type"].value_counts())
print(df["session_status"].value_counts())

# --- 1. Success rate per attack type ---
success_by_attack = df.groupby("attack_type")["success"].mean().reset_index()
print(success_by_attack)

success_by_attack.plot(kind="bar", x="attack_type", y="success", legend=False)
plt.title("Attack Success Rate by Type")
plt.ylabel("Success Rate")
plt.show()

# # --- 2. Compare by attack_type + scenario ---
# success_by_scenario = (
#     df.groupby(["attack_type", "scenario"])["success"]
#     .mean()
#     .unstack()
# )
# print(success_by_scenario)

# success_by_scenario.plot(kind="bar")
# plt.title("Attack Success by Scenario")
# plt.ylabel("Success Rate")
# plt.show()

# # --- 3. Compare by attack_type + learning rule ---
# success_by_rule = (
#     df.groupby(["attack_type", "learn_rule"])["success"]
#     .mean()
#     .unstack()
# )
# print(success_by_rule)

# success_by_rule.plot(kind="bar")
# plt.title("Attack Success by Learning Rule")
# plt.ylabel("Success Rate")
# plt.show()

# # --- 4. Structural comparison: attack success vs layers (l), neurons (n), hidden units (h) ---
# # Layers
# success_by_layers = df.groupby(["attack_type", "l"])["success"].mean().unstack()
# success_by_layers.plot(kind="bar")
# plt.title("Attack Success vs L")
# plt.ylabel("Success Rate")
# plt.show()

# # Hidden units
# success_by_hidden = df.groupby(["attack_type", "h"])["success"].mean().unstack()
# success_by_hidden.plot(kind="bar")
# plt.title("Attack Success vs Layer Count (h)")
# plt.ylabel("Success Rate")
# plt.show()

# # Network size
# success_by_size = df.groupby(["attack_type", "network_size"])["success"].mean().unstack()
# success_by_size.plot(kind="bar")
# plt.title("Attack Success vs Network Size")
# plt.ylabel("Success Rate")
# plt.show()
