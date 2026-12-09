
# AI-FOIL - Module Import

from calculations import calculate_reynolds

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
