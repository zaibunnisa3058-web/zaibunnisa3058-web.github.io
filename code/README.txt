Engineering examples | Zaib Un Nisa

Reproduce the results
Use Python 3 with NumPy, SciPy and Matplotlib. The calculations were checked
with Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and Matplotlib 3.10.8.
Run these commands from the code directory in the order shown.

    python -m pip install numpy scipy matplotlib
    python cooling_network.py
    python duct_section.py
    python structural.py
    python figures.py

The first three scripts write the five CSV files in this directory.
The last script reads arm.csv, solves the velocity and stress fields again
and creates drawings and plots in figures/. It does not generate the CAD
renders or research schematics. Last digits can vary with the linear solver.

1. How a shallow passage affects flow
Six parallel passages share 0.50 L/min. Each is 80 mm long and 2 mm wide.
The reference height is 1 mm. Channel 4 loses 0 to 100 micrometres in
1 micrometre steps. The fluid has a dynamic viscosity of 0.00089 Pa s.
The laminar, fully developed model assumes no slip and a common pressure
drop across the six straight channels. Inlets and manifolds are omitted.

cooling_results.csv gives the branch flows and pressure for all 101 cases.
The browser runs the same series expression in model.js. The sum of the
branch flows must equal the inlet flow. At a height of 0.90 mm, the fourth
branch carries 0.0661078 L/min and the pressure drop is 900.615 Pa.

duct_section.py checks both end cases using a double sine series and a
finite difference solution of the axial momentum equation on three grids.
section.csv gives the mesh intervals, integrated flow, relative difference
from the series solution and maximum axial velocity. The series pressure
drop is supplied to the numerical solver. These are fixed pressure checks
of cross section flow, not a separate solution for the network pressure.

2. Cold plate CP01
The assembled concept measures 180 by 100 by 12 mm. Six channels are
180 mm long, 4 mm wide and 3 mm deep. The centre spacing is 14 mm.
Water has a density of 997 kg/m³ and a heat capacity of 4,180 J/(kg K).
The load of 120 W enters the water. energy.csv reports seven flow rates.
The plots evaluate the same formulas on a finer grid of 121 flow rates.
At 0.60 L/min the friction loss is 54.80 Pa per path, the Reynolds number
is 533.4 and the mean water temperature rise is 2.88 K. Wall temperatures,
contact resistance and the loss through the rest of the loop are excluded.

3. Bracket arm BR03
The model uses N, mm and MPa. A fixed edge at x = 0 supports an arm of
length 140 mm, depth 8 mm and width 50 mm. The end traction totals 400 N
downward. Young's modulus is 200,000 MPa and Poisson's ratio is 0.30.
Plane stress triangles represent the arm alone. arm.csv records five
meshes, mean downward tip displacement, reaction force, reaction moment
in N mm and the relative difference from the beam reference, 0.85750 mm.
The last two displacements are 0.84495 and 0.85529 mm. Local stress at
the ideal clamp is sensitive to the mesh. The stress plot magnifies the
displacement by 10 and caps the colour scale at 110 MPa.

4. Pump skid rail SK02
One simply supported 1.2 m rail takes half an assumed 2,000 N equipment
load. The two forces of 500 N act 0.3 m from each end. The hollow section
is 80 mm deep and 40 mm wide with a 4 mm wall. The beam solver uses SI
units and a Young's modulus of 200 GPa. rail.csv reports positive downward
deflection in mm. All five meshes put both loads on nodes. Cubic Hermite
elements then reproduce the analytical midspan result of 0.17397 mm.
The single rail model omits frame weight, connections and vibration.

Scope
These independent examples were prepared with AI assistance. They use
idealized geometry, constant properties and assumed loading. They do not
establish a component rating, a measured result or an industrial design.
The other projects on the site describe separate research work.

Numerical fields
Run python export_tecplot.py to reproduce the four Tecplot ASCII archives.
Extract each DAT file before opening. The channel file contains two zones.
The arm file uses 40,960 triangles with displacements at the nodes. The
rail file uses beam theory through the depth at the 65 beam nodes, with
positive downward deflection and positive axial tension. The energy map
uses flow and load as its axes for 7,381 operating points. It extends the
120 W example at fixed fluid properties. None of those axes represent
spatial coordinates on the plate. See wake/README.md for the separate
cylinder study, its C++ solver, verification and the fifth archive.

Run python maps.py to create the thermal operating map, rail stresses and
three illustrative calculations. The latter use an ideal Darcy relation,
a power law and a classical conduction limit. They contain no private
results. The separate snapshot example is in wake/pod.py.

New examples and playback

Read rom/README.md and cp01/README.md for the wake and thermal models.
For video rendering in a working copy, regenerate both sets of fields in
their respective folders. From code, also prepare the original cycle:

    mkdir -p wake/cycle
    cd wake/cycle
    g++ -O3 -march=native -fopenmp-simd -std=c++17 ../wake.cpp -o wake_solver
    ./wake_solver 30 .04 12 frames
    cd ../..
    python -m pip install pillow
    OPENBLAS_NUM_THREADS=1 python films.py

The renderer needs FFmpeg with libx264 and DejaVu Sans. It writes the MP4
files and WebP posters to ../media. Name a film to render it alone, for
example python films.py rom or python films.py thermal. The WebP animations
in wake/ use a separate rendering script.

Industrial design studies

Read rack/README.md for DC01, a server cold plate, and ring/README.md for
WR01, a press fitted pump wear ring. Each folder has a package.zip with
its own calculation, parametric CAD, STEP and DXF files, A3 drawing set,
parts list, plots, data, assembly video and the scripts to rebuild them.

In the extracted code/rack or code/ring directory, run design.py first,
then geometry.py and plots.py. The CAD checks reopen the exported solids
and verify their dimensions, volumes and fit. Follow the study README for
dependencies, drawing generation and Blender commands. The tolerances
are design proposals. No part was tested in a workshop for these studies.

For the electronics cooling fixture TI01, read interface/README.md.
Run thermal.py for the 3D conduction model and the gap study. The separate
geometry.py and drawing.py scripts produce manufacturing review files.
The complete package is in interface/package.zip.
