
import csv
import math

trajectory = []

with open("trajectory.csv", "r") as file:
    reader = csv.DictReader(file)

    for row in reader:
        trajectory.append((
            float(row["Time"]),
            float(row["X"]),
            float(row["Y"])
        ))

velocities = []

for i in range(1, len(trajectory)):
    t1, x1, y1 = trajectory[i - 1]
    t2, x2, y2 = trajectory[i]

    dt = t2 - t1

    vx = (x2 - x1) / dt
    vy = (y2 - y1) / dt

    speed = math.hypot(vx, vy)

    velocities.append((t2, vx, vy, speed))

print("TIME | VX | VY | PIXEL SPEED")

for t, vx, vy, speed in velocities:
    print(f"{t:.3f} | {vx:.1f} | {vy:.1f} | {speed:.1f}")
print("\n--- SMOOTHED PIXEL SPEED ---")

for i in range(len(velocities)):
    start = max(0, i - 1)
    end = min(len(velocities), i + 2)

    average_speed = sum(
        velocities[j][3]
        for j in range(start, end)
    ) / (end - start)

    print(
        f"Time: {velocities[i][0]:.3f}s | "
        f"Smoothed speed: {average_speed:.1f} px/s"
    )