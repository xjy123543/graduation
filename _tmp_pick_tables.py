import csv
from pathlib import Path
from collections import defaultdict

base = Path(r"e:/Desktop/bishe_code/data_ana_corr_results")

# table 3-2
cluster_targets = defaultdict(list)
with open(base / "pick_target_clusters.csv", "r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        cid = int(row["cluster_id"])
        cluster_targets[cid].append(row["target"])

print("TABLE32")
for cid in sorted(cluster_targets):
    targets = cluster_targets[cid]
    print(f"{cid}\t{len(targets)}\t" + " | ".join(targets))

# table 3-3
top = defaultdict(list)
with open(base / "pick_cluster_factor_rankings.csv", "r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    for row in reader:
        cid = int(row["cluster_id"])
        if len(top[cid]) < 10:
            top[cid].append(row)

print("TABLE33")
for cid in sorted(top):
    print(f"CLUSTER {cid}")
    for i, row in enumerate(top[cid], start=1):
        print(
            f"{i}\t{row['feature']}\t{float(row['rank_score']):.6f}\t{float(row['mantel_strength']):.6f}\t{float(row['color_score']):.6f}"
        )
