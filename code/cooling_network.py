"""Independent cooling calculations. Python 3 and NumPy required.
Run this script to write cooling_results.csv in the current directory.
Results describe idealized channels, not tested hardware.
"""
import csv
import numpy as np

def conductance(width, height, length, viscosity=0.00089):
    if min(width,height,length,viscosity)<=0:
        raise ValueError("All dimensions and viscosity must be positive.")
    n = np.arange(1, 400, 2, dtype=float)
    correction = 1 - 192*height/(np.pi**5*width)*np.sum(
        np.tanh(n*np.pi*width/(2*height))/n**5)
    return width*height**3*correction/(12*viscosity*length)

def height_study(reduction_um):
    if not 0 <= reduction_um <= 100:
        raise ValueError("Reduction must be from 0 to 100 micrometres.")
    c = np.full(6, conductance(.002, .001, .08))
    c[3] = conductance(.002, .001-reduction_um*1e-6, .08)
    pressure = (.5/60000)/c.sum()
    flow = c*pressure*60000
    assert np.isclose(flow.sum(), .5, rtol=1e-12)
    return flow, pressure

def energy_study(flow_l_min):
    if not np.isfinite(flow_l_min) or flow_l_min<=0:
        raise ValueError("Use a positive water flow rate.")
    flow = flow_l_min/60000
    pressure = flow/(6*conductance(.004, .003, .18))
    bulk_rise = 120/(997*4180*flow)
    return pressure, bulk_rise

def main():
    with open("cooling_results.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["reduction_um", *["flow_%d_L_min"%i for i in range(1,7)], "pressure_Pa"])
        for reduction in range(101):
            flow, pressure = height_study(reduction)
            w.writerow([reduction, *flow, pressure])
    flow, pressure = height_study(100)
    assert abs(flow[3]-.066107796633)<1e-10
    assert abs(pressure-900.615075324)<1e-7
    dp, rise = energy_study(.6)
    print("Energy study at 0.6 L/min:", dp, "Pa;", rise, "K bulk rise")
    print("Wrote cooling_results.csv")

if __name__ == "__main__":
    main()
