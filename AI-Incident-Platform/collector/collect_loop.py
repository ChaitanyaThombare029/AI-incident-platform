import os
import time
from docker_metrics import collect_stats

os.makedirs("data", exist_ok=True)

csv_path = "data/metrics.csv"

while True:
    df = collect_stats()

    df.to_csv(
        csv_path,
        mode="a",
        header=not os.path.exists(csv_path),
        index=False
    )

    print(f"Collected {len(df)} rows")

    time.sleep(10)