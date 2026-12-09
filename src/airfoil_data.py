
"""
AI-FOIL
Airfoil Geometry Data Module
"""

import numpy as np

# Airfoil definition
AIRFOIL_NAME = "NACA 4412"

# Geometric parameters
CHORD_LENGTH = 1.0       # meters
MAX_CAMBER = 0.04        # 4% of chord
CAMBER_POSITION = 0.40   # 40% of chord
MAX_THICKNESS = 0.12     # 12% of chord

# Generate chordwise coordinates
NUM_POINTS = 100

x = np.linspace(0, CHORD_LENGTH, NUM_POINTS)

# Display airfoil information
print("AI-FOIL | AIRFOIL DATA")
print("-" * 35)
print(f"Airfoil: {AIRFOIL_NAME}")
print(f"Chord length: {CHORD_LENGTH} m")
print(f"Maximum camber: {MAX_CAMBER * 100}%")
print(f"Camber position: {CAMBER_POSITION * 100}%")
print(f"Maximum thickness: {MAX_THICKNESS * 100}%")
print(f"Number of coordinates: {len(x)}")
print("-" * 35)
print("AIRFOIL DATA READY!")
