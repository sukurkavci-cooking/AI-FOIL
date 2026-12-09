
# AI-FOIL - Module Import

import sys
from pathlib import Path

# calculations.py stays in src/, so add src/ to the import path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from calculations import calculate_reynolds  # noqa: E402

density = 1.225
velocity = 30
chord_length = 1.0
viscosity = 0.0000181

result = calculate_reynolds(
    density,
    velocity,
    chord_length,
    viscosity
)

print("AI-FOIL Reynolds Calculation")
print("Reynolds Number:", result)
