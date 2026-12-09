
velocity = float(input("Enter flow velocity (m/s): "))

if velocity > 50:
    print("High velocity flow")
elif velocity > 20:
    print("Medium velocity flow")
else:
    print("Low velocity flow")
