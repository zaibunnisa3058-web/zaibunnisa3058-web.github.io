# How fast does a cylinder wake grow?

[Read the report](https://zaibunnisa3058-web.github.io/projects/start/) · [Watch the comparison](https://zaibunnisa3058-web.github.io/media/start.mp4) · [Download the cases and results](https://zaibunnisa3058-web.github.io/code/start/study.zip)

A circular cylinder starts moving through still fluid. By the time it travels six diameters, the measured reverse flow region extends 1.79 diameters behind the body. The two OpenFOAM calculations predict 1.816 and 1.819. At twelve diameters the same predictions have grown to 2.110 and 2.116, while the measured length has levelled off at 1.96.

This independent numerical exercise uses published measurements. It is separate from the [Re = 100 vortex shedding project](https://zaibunnisa3058-web.github.io/projects/wake/). The mesh design was requested from GPT 6.3 Astra without the data or the example scores. The implementation, checks and technical material were prepared with AI assistance. The experiment belongs to Coutanceau and Bouard. No new laboratory tests, commercial designs or comparisons with other AI models are claimed.

## Why the two Reynolds numbers matter

The original research groups a family of experiments near Re = 40. Figure 8 labels the measured length series at a diameter ratio of 0.07 as Re = 41. The six velocity profiles in Figure 4 are labelled Re = 40. The length comparison uses 41. The early velocity comparison runs separately at 40. It tests agreement between the two grids, since an independently traceable set of measured velocities was unavailable.

* M. Coutanceau and R. Bouard (1977), Journal of Fluid Mechanics 79(2), 257–272, Part 2, [DOI 10.1017/S0022112077000147](https://doi.org/10.1017/S0022112077000147). Source of the nine ratios in lab.csv, Table 2 on page 270. Figures 4 and 8 identify the two conditions.
* A. Pérez Ortiz (2015), [Tidal Resource Modelling for Sites in the Vicinity of an Island near a Landmass](https://era.ed.ac.uk/server/api/core/bitstreams/db4041f0-420f-4a1c-a37d-0de13192483a/content#page=91), Engineering Doctorate, University of Edinburgh, Table 4.8. This second transcription lists the same observations under nominal Re = 40.

## Reproduce the study

Use Linux with the OpenFOAM environment active. The calculation ran in double precision on OpenFOAM v1912 patch 200626, using the Debian distribution. The Python analysis used Python 3.12. The optional movie needs FFmpeg with libx264. Commands assume this directory is the working directory. Use a fresh directory for new runs. The solver writes several GB of temporary fields.

```sh
python3 -m pip install -r requirements.txt
python3 verify.py
bash runs.sh
python3 analyse.py
python3 observations.py
python3 verify.py
python3 profile.py
python3 visuals.py
```

The first verification works on the included data without OpenFOAM. The other commands regenerate the cases, results, upper half field archive, figures and video. Solver and library versions can affect the final digits. The case templates in the website ZIP contain untouched input files. The runner generates identical inputs in runs/ and will refuse to overwrite an existing run. For a single case use the following commands in a fresh directory containing cases.py.

```sh
python3 cases.py example --re 41 --dt 0.005 --mesh astra
```

To stop after writing the dictionaries, add the option `--write-only`. The solver sequence inside the resulting directory is as follows.

```sh
blockMesh
checkMesh
potentialFoam -initialiseUBCs -writePhi
icoFoam
```

## Boundary conditions and method

D = 1 m and U = 1 m/s are reference scales. The viscosity is UD/Re in square metres per second. The centre is (0,0) and the upper half spans x/D from −10 to 22 and y/D from 0 to 1/0.14. The extrusion is 0.1 D thick with one cell and empty front and back patches. In the body frame, both the inlet and upper wall have velocity (1,0,0). The cylinder is stationary with no slip. The centreline is a symmetry plane. Outlet kinematic pressure is zero with zero normal gradient for velocity. Pressure uses zero normal gradient on the inlet, cylinder and upper wall.

The velocity initialization approximates the instantaneous potential flow at startup. The transient solver uses backward time integration, central face interpolation for momentum convection, corrected Laplacians, two PISO correctors and one nonorthogonal correction per corrector. The symmetry assumption suppresses antisymmetric modes. The parallel walls cannot match the three dimensional shape of the original tank. Startup details, boundaries and spatial resolution all warrant additional tests. The present calculation does not isolate any one cause of the differences.

## Reading the runs

* a40 and a41 use Astra's block grading. b40 and b41 keep all block counts and change the ratios to four. All four have 9,216 cells and step 0.005. The number denotes Re.
* The suffix half halves the time step to 0.0025 on the original mesh. The suffix ref increases every block count in the plane by a factor of 1.5 for 20,736 cells, also with step 0.0025. Compare each ref result to half at the same Reynolds number.
* mesh_brief.txt records the design constraints and returned parameters. The control was chosen to test mesh spacing. This is a single mesh design, with no claim about general model performance.
* A separate 20,736 cell run at Re = 41 with step 0.005 became unstable. Its peak Courant number was 2.9214 and the maximum x velocity at the last output exceeded 3.88 U. The smaller time step eliminated those large excursions. The rejected result is excluded from all scores and the video. To examine the diagnostic separately, run `python3 cases.py diagnostic --re 41 --scale 1.5 --dt .005 --interval .5`.

## Files and calculations

* results/lengths.csv contains all nine measured lengths and the ten accepted predictions at each time. Signed error is calculated length minus measured length, both divided by D. The root mean square uses equal weights at the nine observations. Time spacing between observations is uneven.
* results/errors.csv gives the root mean square, mean absolute, maximum absolute and final signed errors for Re = 41. results/sensitivity.csv compares meshes, time steps and Reynolds numbers. The largest change on time step halving was below 0.00090 D for the length and below 0.00071 U for the early probe. Screening limits were 0.005 D and 0.005 U. They are study choices, independent of measurement uncertainty.
* The maximum spatial change at Re = 41 was 0.02787 D. The refined result at the end was 2.13721 D, farther from the experiment. The observed mesh effect exceeds the difference between the original scores. Two mesh sizes do not establish a convergence rate or a grid independent answer.
* results/checks.csv contains checkMesh metrics, the highest Courant number, the maximum final local continuity residual and the maximum saved inlet versus outlet flux imbalance divided by the inlet magnitude. The imbalance is calculated from the written face fluxes. All ten accepted cases had a peak Courant number below 0.408 and imbalance below 2 × 10⁻¹². Conservation alone does not validate a flow field.
* Each case CSV records length from a linear crossing and a shape preserving cubic crossing, plus axial velocity at 2.55 D and flux imbalance. The axis files contain the tangential speeds of cells adjacent to the symmetry patch at the corresponding face centres. This is a finite volume estimate of the axial profile. The end of the wake is the first change from negative to positive behind the body, excluding the surface stagnation point. Subtract 0.5 from the crossing in x/D. Before reverse flow appears, the recorded length is zero.
* results/early.csv samples the four Re = 40 calculations at 89 stations every 0.05 D from 0.60 D to 5.00 D at t* = 2.7. Baseline profiles differ by 0.00086334 U in the root mean square sense. No number in this table is a measured velocity.
* observations.npz contains coordinates, quadrilateral connectivity indexed from zero, cell centres, downstream axis indices and the original written velocity components for a41 at the nine comparison times. Arrays are in SI reference units, numerically equal to x/D, y/D, u/U and v/U. The Tecplot download contains the final upper half field in quadrilateral block format.
* visuals.py reconstructs the streamfunction from signed face fluxes per unit depth. It checks the reconstructed differences on every mesh edge. The reflected field shows the imposed symmetry. The dark line is calculated from the centreline zero crossing. The movie shows 120 consecutive outputs spaced 0.1 apart in dimensionless time, with one extra second held at each of the nine observations. Streamlines show the instantaneous flow direction, not particle paths.
