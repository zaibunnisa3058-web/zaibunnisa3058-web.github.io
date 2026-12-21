# Independent calculations for the engineering reports

Run the script in a working copy of this repository. It needs Python 3, NumPy and the original tables and design function in the neighbouring folders. It writes 15 CSV files here. Keep Python assertions enabled.

```sh
python -B code/checks/review.py
```

The script uses the supplied case data. It does not launch OpenFOAM or rerun structural and thermal solvers. Numerical agreement checks arithmetic under the stated assumptions. Only the cylinder start study here uses laboratory observations.

## Geometry and thermal design

* [Rack plate](rack.csv) calls [hydraulic](../rack/design.py) for each depth tolerance with and without a 1 Pa supply deficit. A negative allowable deficit means that the passage needs extra pressure to reach 95 mL/min.
* [Pump ring](ring.csv) uses all 128 option B combinations in [corners.csv](../ring/corners.csv). Minimum gap and maximum flow can occur on different assemblies. Each threshold is calculated before rounding.
* [Interface](interface.csv) subtracts pad resistance from the total allowable thermal resistance at each [cooling condition](../interface/cooling.csv). Positive margins are below the assumed 55 °C limit.
* [Channel flow](plate.csv) rescales [the original flows](../cooling_results.csv) to the initial pressure drop using linear hydraulic resistance.
* [Energy balance](energy.csv) adds the flow for a 2 K water temperature rise to [the original operating points](../energy.csv). Hydraulic power covers the passages only.
* [Heater footprints](thermal.csv) compares local temperatures at the [sample stations](../cp01/stations.csv). The final column is the difference between the strip peak and that strip temperature at the selected station.
* [Thermal reconstruction](heatpod.csv) pools the six [held out cases](../cp01/thermal_pod.csv). Mode identifiers 0 and −1 denote linear and cubic interpolation. The surface RMS uses equal numbers of points per field.

## Dynamics and structural checks

* [Impulsive start](start.csv) uses [lengths.csv](../start/lengths.csv) for all nine Re = 41 observations. The first six and last three are disjoint. Each residual is simulation minus measurement in cylinder diameters. See the [OpenFOAM report](../start/README.md) for the case names.
* [Vortex shedding](wake.csv) finds upward crossings in the two [probe records](../wake/trace.csv) by linear interpolation. A period crossing a window boundary is excluded from both shorter windows.
* [Bracket](bracket.csv) adds first order motion from an assumed mount angle to [the finest computed deflection](../arm.csv) and a beam estimate. Rotation is converted to radians. This does not solve the fixture.
* [Rail](skid.csv) varies the share of load on one rail and checks the symmetric limit against [the beam results](../rail.csv). The total applied load stays fixed.

## Reduced models

* [Wake compression](pod.csv) uses the [singular values](../wake/modes.csv). The count includes the mean, spatial modes and time coefficients without file metadata.
* [Forecast](rom.csv) groups the [240 held out frames](../rom/trace_test.csv) into four seconds. An arithmetic mean of individual relative errors differs from a single norm over all frames.
* [Sensor noise](sensors.csv) checks the [variance relationship](../rom/noise.csv) before solving for a 10% error budget. The model assumes independent additive noise.
* [Spectral analysis](spod.csv) uses the [frequency spectrum](../rom/spectrum.csv) at the supplied bin width. The integrated share includes all modes. The final column normalizes the first mode within one frequency bin.
