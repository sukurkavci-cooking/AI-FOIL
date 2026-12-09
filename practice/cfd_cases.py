
# AI-FOIL - CFD Case Parameters

cfd_case = {
    "airfoil": "NACA 4412",
    "velocity": 30.0,
    "angle_of_attack": 5.0,
    "reynolds_number": 2030386.74
}

print("CFD Simulation Parameters")
print("-------------------------")

print("Airfoil:", cfd_case["airfoil"])
print("Velocity:", cfd_case["velocity"], "m/s")
print("Angle of Attack:", cfd_case["angle_of_attack"], "degrees")
print("Reynolds Number:", cfd_case["reynolds_number"])
