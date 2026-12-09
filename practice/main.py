
print("Hello;AI-FOIL!, its sukurkavci-cooking")


# Airfoil flow conditions

density = 1.225
velocity = 30
chord_length = 1.0
dynamic_viscosity = 0.0000181

# Reynolds number calculation

reynolds_number = (density * velocity * chord_length) / dynamic_viscosity

print("Airfoil: NACA 4412")
print("Velocity:", velocity, "m/s")
print("Reynolds Number:", reynolds_number)
