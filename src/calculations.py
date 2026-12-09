

# AI-FOIL - Engineering Calculations

def calculate_reynolds(density, velocity, chord_length, viscosity):

    reynolds = (density * velocity * chord_length) / viscosity

    return reynolds


# Test conditions

if __name__ == "__main__":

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

    print("Reynolds Number:", result)

