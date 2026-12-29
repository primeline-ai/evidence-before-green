def area(time, concentration):
    # Seeded defect: every interval is treated as one time unit.
    return sum((a+b)/2 for a,b in zip(concentration, concentration[1:]))
