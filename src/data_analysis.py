
# AI-FOIL - CFD Data Analysis

angles_of_attack = [-4, 0, 4, 8, 12, 16]

lift_coefficients = [0.12, 0.35, 0.72, 1.05, 1.28, 1.10]

print("NACA 4412 - CFD Results")
print("------------------------")

for i in range(len(angles_of_attack)):

    print(
        "Angle:", angles_of_attack[i],
        "degrees | CL:", lift_coefficients[i]
    )
