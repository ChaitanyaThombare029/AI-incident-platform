import subprocess
import pandas as pd
from datetime import datetime


def get_container_status():
    """
    Returns:
    {
        "payment": "Up 2 hours (healthy)",
        "product-catalog": "Up 2 hours (unhealthy)"
    }
    """

    result = subprocess.run(
        [
            "docker",
            "ps",
            "--format",
            "{{.Names}},{{.Status}}"
        ],
        capture_output=True,
        text=True
    )

    status_map = {}

    for line in result.stdout.strip().split("\n"):

        if not line:
            continue

        parts = line.split(",", 1)

        if len(parts) == 2:
            status_map[parts[0]] = parts[1]

    return status_map


def collect_stats():
    """
    Collect CPU, memory, state and health
    for all running containers.
    """

    result = subprocess.run(
        [
            "docker",
            "stats",
            "--no-stream",
            "--format",
            "{{.Name}},{{.CPUPerc}},{{.MemPerc}}"
        ],
        capture_output=True,
        text=True
    )

    status_map = get_container_status()

    rows = []

    for line in result.stdout.strip().split("\n"):

        if not line:
            continue

        parts = line.split(",")

        if len(parts) != 3:
            continue

        try:
            service = parts[0]
            cpu = float(parts[1].replace("%", ""))
            memory = float(parts[2].replace("%", ""))

            status = status_map.get(service, "unknown")

            state = "unknown"
            health = "unknown"

            if "Up" in status:
                state = "running"

            if "(healthy)" in status:
                health = "healthy"
            elif "(unhealthy)" in status:
                health = "unhealthy"

            rows.append({
                "timestamp": datetime.now(),
                "service": service,
                "cpu": cpu,
                "memory": memory,
                "state": state,
                "health": health
            })

        except ValueError:
            continue

    return pd.DataFrame(rows)


if __name__ == "__main__":

    df = collect_stats()

    print("\nColumns:")
    print(df.columns)

    print("\nSample Data:")
    print(df.head())