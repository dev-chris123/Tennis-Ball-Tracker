
import csv
import matplotlib.pyplot as plt

frames = []
x_positions = []
y_positions = []
times = []

with open("trajectory.csv", "r") as file:
    reader = csv.DictReader(file)

    for row in reader:
        frames.append(int(row["Frame"]))
        x_positions.append(float(row["X"]))
        y_positions.append(float(row["Y"]))
        times.append(float(row["Time"]))

plt.figure(figsize=(10, 6))

plt.plot(x_positions, y_positions, marker="o")

plt.gca().invert_yaxis()

plt.xlabel("X Position (pixels)")
plt.ylabel("Y Position (pixels)")
plt.title("Tennis Ball Trajectory")

plt.grid(True)
plt.show()
