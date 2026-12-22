# Zaib Numerics | Zaib Un Nisa, PhD

[Portfolio](https://zaibunnisa3058-web.github.io/) · [Journal articles](https://zaibunnisa3058-web.github.io/#publications) · [Google Scholar](https://scholar.google.com/citations?user=zR9hX70AAAAJ&hl=en)

My [research](https://zaibunnisa3058-web.github.io/#projects) covers water treatment, heat transfer and the interaction of fluids with flexible structures. The site also lists my university appointments, teaching and publications.

Browse the [engineering projects](https://zaibunnisa3058-web.github.io/#industry) by subject. Each report includes the calculation, a short demonstration and three frames to inspect alongside the results. The [sensitivity calculations](code/checks/README.md) and [research examples](code/research/README.md) include their input sources and limits.

## Industrial design

These calculations use proposed dimensions and tolerances. They describe design choices before a prototype is built.

**[Cold plate drawing review](https://zaibunnisa3058-web.github.io/examples/cold-plate-depth/)**  
A reading of 3.011 mm can pass both hydraulic checks yet leave the finished water passage too deep. The [process sheets](code/rack/process/ProcessSheets.pdf) locate the proposed inspection points. The [worked example](code/rack/process/README.md) checks the trial allowances against the assembly drawing.

**[Cold plate inspection](https://zaibunnisa3058-web.github.io/examples/cold-plate-inspection/)**  
In the simulated pattern, H6 can clear its stud and exceed the position tolerance by 9.71 µm. [Editable assembly](code/rack/inspection/DC01_B.FCStd) · [Inspection check](code/rack/inspection/README.md) · [Mechanical design sequence](https://zaibunnisa3058-web.github.io/examples/#mechanical)

**[Server cold plate](https://zaibunnisa3058-web.github.io/projects/rack/)**  
A 1 Pa difference left one passage short of water. Raising the flow helped, but the pressure margin fell to just 0.20 Pa in the trial calculation. [Drawing set](code/rack/drawing.pdf) · [Project files](code/rack/package.zip)

**[Pump wear ring](https://zaibunnisa3058-web.github.io/projects/ring/)**  
One fit left too little room for the rotor. Another leaked too much. The remaining option cleared the gap target by 3.59 µm. [Drawing set](code/ring/drawing.pdf) · [Project files](code/ring/package.zip)

**[Electronics cooling fixture](https://zaibunnisa3058-web.github.io/projects/interface/)**  
All 16 revised fits met the compression limits. A change in thermal contact pushed the heater above 55 °C. [Drawing set](code/interface/drawing.pdf) · [Project files](code/interface/package.zip)

## Flow and structural mechanics

**[Wake growth in a tow test](https://zaibunnisa3058-web.github.io/projects/start/)**  
Two meshes agreed closely on wake length. Both predicted continued growth after the tank measurements levelled off. [OpenFOAM package](code/start/study.zip) · [Results](code/start/lengths.csv)

**[Vortex shedding behind a cylinder](https://zaibunnisa3058-web.github.io/projects/wake/)**  
Two probes 30 cm apart give the same shedding frequency to three decimal places. Their peaks arrive at different times. [Frequency and grid checks](code/wake/summary.csv)

**[Bending of a steel bracket](https://zaibunnisa3058-web.github.io/projects/bracket/)**  
The first mesh missed more than 0.4 mm of tip movement. The finest one came within 0.26% of the beam estimate. [Refinement data](code/arm.csv)

**[Pump skid rail](https://zaibunnisa3058-web.github.io/projects/skid/)**  
Four beam elements and 64 gave the same deflection. The locations of the two loads explain why. [Beam comparison](code/rail.csv)

## Cooling and heat transfer

**[Flow in six parallel passages](https://zaibunnisa3058-web.github.io/projects/plate/)**  
The inlet reading stayed constant. A 0.10 mm change in one passage cut its flow by 20.7%. [Flow sweep](code/cooling_results.csv)

**[Cold plate energy balance](https://zaibunnisa3058-web.github.io/projects/energy/)**  
Doubling flow halves the water temperature rise. The hydraulic power for the straight passages rises fourfold. [Operating points](code/energy.csv)

**[Heat spreading through the plate](https://zaibunnisa3058-web.github.io/projects/thermal/)**  
Both heaters gave the same outlet temperature. The narrow strip made the hottest point on the plate 4.45 K warmer. [Model and geometry](code/cp01/README.md)

**[Reduced model for surface temperature](https://zaibunnisa3058-web.github.io/projects/heatpod/)**  
Three modes reduced storage by about 43%. Direct cubic interpolation still gave the smaller peak error. [Test cases](code/cp01/thermal_pod.csv)

## Flow data and reduced models

**[Reconstructing one cycle with POD](https://zaibunnisa3058-web.github.io/projects/pod/)**  
Two patterns capture 93.16% of the squared fluctuations. Why does the reconstructed wake still have 26.16% error? [Mode data](code/wake/modes.csv)

**[Forecasting a wake with DMD](https://zaibunnisa3058-web.github.io/projects/rom/)**  
Eight modes forecast four seconds of the wake with 4.72% error. Replaying a fixed cycle gives 23.65%. [Reproduction guide](code/rom/README.md)

**[Reconstruction from eight probes](https://zaibunnisa3058-web.github.io/projects/sensors/)**  
Eight virtual probes gave 5.08% error. With 0.05 m/s of simulated noise, the error nearly doubled. [Noise study](code/rom/noise.csv)

**[Separating frequencies with SPOD](https://zaibunnisa3058-web.github.io/projects/spod/)**  
The 6 Hz pattern repeats twice as fast. The 3 Hz peak has about 23 times its spectral density. [Spectrum](code/rom/spectrum.csv)

## Research and industry collaborations

The interactive calculations in these pages illustrate the methods. The research descriptions identify which results come from the papers and the manuscript. Client files and results remain private.

**[Water treatment reactor](https://zaibunnisa3058-web.github.io/projects/reactor/)**  
I compared inlet designs and porous materials to find where water could take a short path through a treatment reactor. Lakehead University and BioLargo Canada

**[Battery module](https://zaibunnisa3058-web.github.io/projects/cells/)**  
An aluminium insert narrowed the temperature range across four cells from about 19.0 °C to 6.1 °C along one line. Research manuscript

**[Flexible plate in a moving fluid](https://zaibunnisa3058-web.github.io/projects/fsi/)**  
Changing the fluid changed the length of the bending waves and the stress near the trailing edge of the plate. [Physics of Fluids](https://doi.org/10.1063/5.0356185)

**[Recurring structures in flow data](https://zaibunnisa3058-web.github.io/projects/decomposition/)**  
I used Python to isolate patterns in simulated flow. A reconstruction check shows what a high percentage of captured energy can hide. University of Alberta

**[Natural convection near a vertical wall](https://zaibunnisa3058-web.github.io/projects/nanofluid/)**  
The faster mixture near the wall became the slower one farther out. The answer depended on where velocity was compared. [Chinese Journal of Physics](https://doi.org/10.1016/j.cjph.2019.02.029)

## Reproducing the calculations

The [examples](https://zaibunnisa3058-web.github.io/examples/) use public benchmarks and assumed dimensions. Each report describes the model, the checks and the limits of the result. No industrial or university data files are included. The [instructions](code/README.txt) describe how to reproduce the Python results. The [cylinder study](code/wake/README.md) covers the C++ solver and the snapshot analysis.

## Publications

The [CSV file](publications.csv) gives author lists, titles, journals, issue years, page ranges or article numbers, and article links. Dates refer to journal issues. One article links directly to the journal because a DOI could not be confirmed.

## Website

GitHub Pages serves the static files in this repository. Open index.html in a browser or use a local static server. No build step is required. DM Sans and DM Mono are distributed with their font licences in assets.

The playback labels distinguish simulation time, phase, sections and static load cases. [films.py](code/films.py) renders the numerical examples. [industry_movies.py](code/industry_movies.py) combines the assembly views with the calculated results for the plate and ring. [movie.py](code/interface/movie.py) shows the electronics fixture.
