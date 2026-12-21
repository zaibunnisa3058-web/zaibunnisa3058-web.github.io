# Zaib Numerics | Zaib Un Nisa, PhD

[Portfolio](https://zaibunnisa3058-web.github.io/) · [Journal articles](https://zaibunnisa3058-web.github.io/#publications) · [Google Scholar](https://scholar.google.com/citations?user=zR9hX70AAAAJ&hl=en)

My [research](https://zaibunnisa3058-web.github.io/#projects) covers water treatment, heat transfer and the interaction of fluids with flexible structures. The site also lists my university appointments, teaching and publications.

## Industrial design studies

* [Server cold plate](https://zaibunnisa3058-web.github.io/projects/rack/) covers groove dimensions, mounting hole position and how an uneven supply changes the flow through six channels. [Drawing set](code/rack/drawing.pdf) · [Project files](code/rack/package.zip)
* [Pump wear ring](https://zaibunnisa3058-web.github.io/projects/ring/) compares three fits for a stationary leakage test. The model checks how much the bore closes when the ring is installed. [Drawing set](code/ring/drawing.pdf) · [Project files](code/ring/package.zip)
* [Electronics cooling fixture](https://zaibunnisa3058-web.github.io/projects/interface/) connects stop height to pad compression and predicts the temperature under a 60 W heater. [Drawing set](code/interface/drawing.pdf) · [Project files](code/interface/package.zip)

The proposed tolerances and inspection examples are for design review. All three studies use assumed values. No part has been built or tested for this portfolio.

## OpenFOAM and experimental data

[Growth of a cylinder wake](https://zaibunnisa3058-web.github.io/projects/start/) compares two meshes with nine published lengths and explains the effect of changing the time step and Reynolds number. [OpenFOAM package](code/start/study.zip) · [Results](code/start/lengths.csv) · [Video](media/start.mp4)

## Numerical examples

The [examples](https://zaibunnisa3058-web.github.io/examples/) use public benchmarks and assumed dimensions. Each report describes the model, the checks and the limits of the result. No industrial or university data files are included. The [instructions](code/README.txt) describe how to reproduce the Python results. The [cylinder study](code/wake/README.md) covers the C++ solver and the snapshot analysis.

## Publications

The [CSV file](publications.csv) gives author lists, titles, journals, issue years, page ranges or article numbers, and article links. Dates refer to journal issues. One article links directly to the journal because a DOI could not be confirmed.

## Website

GitHub Pages serves the static files in this repository. Open index.html in a browser or use a local static server. No build step is required. DM Sans and DM Mono are distributed with their font licences in assets.

## Engineering studies and videos

[Browse the videos](https://zaibunnisa3058-web.github.io/#films) or inspect the studies and their calculations.

* [A cylinder wake](code/rom/README.md) compares forecasting, frequency decomposition and reconstruction from a few measurements.
* [A liquid cold plate](code/cp01/README.md) compares two heater footprints and tests a reduced model at omitted flow rates.

The playback labels distinguish simulation time, phase, sections and static load cases. [films.py](code/films.py) renders the numerical examples. [industry_movies.py](code/industry_movies.py) combines the assembly views with the calculated results for the plate and ring. [movie.py](code/interface/movie.py) shows the electronics fixture.
