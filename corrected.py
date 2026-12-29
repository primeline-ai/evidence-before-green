def area(time, concentration):
    return sum((time[i]-time[i-1]) * (concentration[i]+concentration[i-1])/2
               for i in range(1, len(time)))
