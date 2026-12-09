
"""
AI-FOIL
NACA 4412 Geometry Generation
"""

import numpy as np
import matplotlib.pyplot as plt
import csv
import os

# NACA 4412 parameters
m = 0.04       # Maximum camber
p = 0.40       # Maximum camber position
t = 0.12       # Maximum thickness
c = 1.0        # Chord length (m)

# Number of coordinate points
N = 200

# Cosine spacing for better leading-edge resolution
beta = np.linspace(0, np.pi, N)
x = (c / 2) * (1 - np.cos(beta))

# Normalized chord coordinate
x_c = x / c

# Thickness distribution
yt = 5 * t * c * (
    0.2969 * np.sqrt(x_c)
    - 0.1260 * x_c
    - 0.3516 * x_c**2
    + 0.2843 * x_c**3
    - 0.1015 * x_c**4
)

# Camber line and its slope
yc = np.zeros_like(x)
dyc_dx = np.zeros_like(x)

for i in range(N):

    if x_c[i] < p:
        yc[i] = (m / p**2) * (2*p*x_c[i] - x_c[i]**2) * c

        dyc_dx[i] = (2*m / p**2) * (p - x_c[i])

    else:
        yc[i] = (
            m / (1-p)**2
            * (1 - 2*p + 2*p*x_c[i] - x_c[i]**2)
            * c
        )

        dyc_dx[i] = (
            2*m / (1-p)**2
            * (p - x_c[i])
        )

# Local surface angle
theta = np.arctan(dyc_dx)

# Upper surface coordinates
x_upper = x - yt * np.sin(theta)
y_upper = yc + yt * np.cos(theta)

# Lower surface coordinates
x_lower = x + yt * np.sin(theta)
y_lower = yc - yt * np.cos(theta)


# Export airfoil coordinates to CSV

os.makedirs("data/processed", exist_ok=True)

csv_path = "data/processed/naca4412_coordinates.csv"

with open(csv_path, mode="w", newline="", encoding="utf-8") as file:

    writer = csv.writer(file)

    # Column headers
    writer.writerow(["x_m", "y_m", "surface"])

    # Upper surface: trailing edge to leading edge
    for i in range(N - 1, -1, -1):
        writer.writerow([x_upper[i], y_upper[i], "Upper"])

    # Lower surface: leading edge to trailing edge
    # Skip first point to avoid duplicating the leading edge
    for i in range(1, N):
        writer.writerow([x_lower[i], y_lower[i], "Lower"])

print(f"Coordinates exported to: {csv_path}")
print(f"Total exported points: {2*N - 1}")


# Display results
print("AI-FOIL | NACA 4412 GEOMETRY")
print("-" * 40)

print(f"Chord length: {c:.2f} m")
print(f"Maximum camber: {m*100:.1f}%")
print(f"Maximum thickness: {t*100:.1f}%")
print(f"Coordinate points per surface: {N}")

print("-" * 40)

# Plot airfoil
plt.figure(figsize=(12, 4))

plt.plot(x_upper, y_upper, label="Upper Surface")
plt.plot(x_lower, y_lower, label="Lower Surface")

plt.plot(x, yc, "--", label="Camber Line")

plt.xlabel("x (m)")
plt.ylabel("y (m)")
plt.title("NACA 4412 Airfoil Geometry")

plt.axis("equal")
plt.grid(True)
plt.legend()

# Save geometry plot
plt.savefig(
    "results/naca4412_geometry.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()

print("Geometry generated successfully!")
print("Plot saved in results/naca4412_geometry.png")
