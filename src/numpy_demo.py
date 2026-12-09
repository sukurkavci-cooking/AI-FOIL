
# AI-FOIL - NumPy Introduction

import numpy as np

# Angle of attack data (degrees)
angles = np.array([-4, 0, 4, 8, 12, 16])

# Lift coefficient data
CL = np.array([0.12, 0.35, 0.72, 1.05, 1.28, 1.10])

# Numerical analysis
print("Angles of Attack:", angles)
print("Lift Coefficients:", CL)

print("Maximum CL:", np.max(CL))
print("Minimum CL:", np.min(CL))
print("Average CL:", np.mean(CL))

# Array operations
print("CL multiplied by 2:", CL * 2)



# --------------------------------
# 2D Arrays - CFD Data Management
# --------------------------------

cfd_data = np.array([
    [-4, 0.12, 0.018, -0.025],
    [ 0, 0.35, 0.012, -0.015],
    [ 4, 0.72, 0.015, -0.010],
    [ 8, 1.05, 0.025, -0.020],
    [12, 1.28, 0.045, -0.035],
    [16, 1.10, 0.085, -0.050]
])

print("\nCFD DATA MATRIX")
print(cfd_data)

print("\nMatrix Shape:", cfd_data.shape)

# Extract individual columns

angles = cfd_data[:, 0]
CL = cfd_data[:, 1]
CD = cfd_data[:, 2]
CM = cfd_data[:, 3]

print("\nAngles:", angles)
print("Lift Coefficients:", CL)
print("Drag Coefficients:", CD)
print("Moment Coefficients:", CM)

# Calculate average coefficients

print("\nAverage CL:", np.mean(CL))
print("Average CD:", np.mean(CD))
