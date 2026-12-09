
# AI-FOIL - CFD Results File Handling (Python practice)
# NOTE: the numbers below are SAMPLE values for practice, not CFD results.

import csv
from pathlib import Path

CSV_PATH = Path(__file__).resolve().parent / "sample_cfd_results.csv"

# Sample CFD results

angles = [-4, 0, 4, 8, 12, 16]
lift_coefficients = [0.12, 0.35, 0.72, 1.05, 1.28, 1.10]
drag_coefficients = [0.018, 0.012, 0.015, 0.025, 0.045, 0.085]

# Write results to CSV

with open(CSV_PATH, "w", newline="") as file:

    writer = csv.writer(file)

    writer.writerow(["AoA", "CL", "CD"])

    for i in range(len(angles)):
        writer.writerow([
            angles[i],
            lift_coefficients[i],
            drag_coefficients[i]
        ])

print("CFD results saved successfully!")

# Read results from CSV

with open(CSV_PATH, "r") as file:

    reader = csv.reader(file)

    for row in reader:
        print(row)
