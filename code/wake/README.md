# Vortex shedding in a confined channel

[Case study](https://zaibunnisa3058-web.github.io/projects/wake/) · [All four runs](summary.csv) · [Fine grid signal](trace.csv)

![Computed vorticity at 12 seconds](vorticity.webp)

How often does the flow switch sides behind the cylinder? The simulated velocity at x = 0.50 m gives a shedding frequency of **3.01324 Hz**. A second probe at x = 0.80 m gives 3.01327 Hz. Both probes sit at y = 0.20 m. These readings come from the numerical model. The study uses no client or laboratory data.

## Reproduce the calculation

Use a C++17 compiler named g++ and Python 3 with NumPy, SciPy, Pillow and Matplotlib. Run the following from the directory containing the scripts. The output goes to a new working directory. The solver writes CSV files to its current working directory.

```sh
python -m pip install numpy scipy pillow matplotlib
mkdir results
cd results
python ../verify.py --run
python ../plot.py
mkdir cycle
cd cycle
../wake_solver 30 .04 12 frames
cd ..
python ../movie.py
```

The last four commands are optional. To check existing runs, run `python ../verify.py` from results. Keep Python assertions enabled. The labelled folders 10, 20, 30 and 20b hold individual trace.csv and field.csv files. The standalone trace.csv here is the full 30 case history. Binary animation samples are row major pairs of native doubles u and v, 123 rows by 303 columns. The last cycle spans 2,489 steps. The 36 samples are rounded to the nearest time step and shown at 60 ms per frame.

## Model and dimensions

The two dimensional domain is 2.20 m by 0.41 m. The cylinder diameter D is 0.10 m and its centre is at (0.20, 0.20) m. The flow starts at rest. A cosine ramp over one second sets the horizontal inlet profile to 6 U s (1 − s), where s = y / 0.41 m. The mean speed U is 1 m/s. The reference density is 1 kg/m³ and the kinematic viscosity is 0.001 m²/s. Hence Re = UD/ν = 100. The top and bottom walls use halfway bounce back. The circular boundary uses interpolation at the exact intersection of each cut link. There is no imposed slip.

The D2Q9 lattice Boltzmann scheme relaxes the even and odd parts of each opposite population pair separately. For N nodes per diameter, Δx = D/N and Δt = u<sub>lat</sub> Δx/U. The lattice viscosity is u<sub>lat</sub>N/Re. The even relaxation time is 0.5 + 3ν<sub>lat</sub>. The product of the two relaxation times after subtracting 0.5 from each is 3/16. The inlet uses velocity reconstruction. At the outlet, density is fixed at one. Velocity and the departure from equilibrium come from the adjacent interior node. The model is weakly compressible.

## Checks and limitations

The solver samples transverse velocity and boundary mass flow every 0.002 s. Linear interpolation gives rising zero crossings between 6 and 12 s. The reciprocal of the mean interval is the frequency f. The Strouhal number is fD/U. The fine grid has 17 complete intervals at probe A. Changing the grid from 20 to 30 nodes per diameter changes St by 0.048%. Grid refinement also changes the time step. Changing lattice speed from 0.04 to 0.025 at N = 20 changes St by 0.059% and also changes compressibility.

The [FEATFLOW DFG 2D 2 reference](https://wwwold.mathematik.tu-dortmund.de/~featflow/en/benchmarks/cfdbenchmarking/flow/dfg_benchmark2_re100.html) reports St = 0.30188 for level 6 at 1/200. This study gives 0.301324, about 0.18% lower. The coarsest grid differs by 1.34%. FEATFLOW uses a natural outlet, a later comparison window and lift to identify the period. This comparison tests the shedding frequency only. It does not establish drag, lift, pressure accuracy or agreement with an experiment.

The fine grid absolute difference between mean inlet and outlet mass flows divided by mean inlet mass flow is 0.0376%. The nonzero difference includes numerical boundary effects and finite time storage. This check is a flux comparison, not a complete transient mass budget. The maximum lattice Mach number at 12 s is 0.154. The summary also records the two half windows and the second probe. The checks in verify.py are regression checks for this example.

The plots show the region x = 0.012 to 0.948 m, y = 0.010 to 0.400 m. Streamlines describe a single instant. Vorticity is ∂v/∂x − ∂u/∂y, clipped to ±32 per second for display. Missing derivative stencils next to the cylinder use the nearest available field value for display only. No wall stress is inferred. Speed colours cover 0 to 2.24 m/s.

## Boundary methods

* [Zou and He, velocity and pressure boundary conditions](https://doi.org/10.1063/1.869307)
* [Bouzidi, Firdaouss and Lallemand, curved boundaries](https://doi.org/10.1063/1.1399290)

## Tecplot data

[Download the zipped ASCII field](wake.zip). Extract wake.dat, then load it as Tecplot ASCII. Choose X_m and Y_m as coordinates. Blank Solid = 1 and use ValidDerivative = 1 for fully supported vorticity derivatives. Use Speed_m_s or Vorticity_per_s for contours and U_m_s and V_m_s for vectors. To regenerate this export, run `python ../export.py` inside results. The grid has 661 × 123 points. The coordinates follow the physical model. To display the same view as the site, use the crop and contour limits above. The figures on the site were drawn with Python.

## Snapshot decomposition

After generating the cycle, run `python ../pod.py` from results to regenerate [the mode table](modes.csv) and the figure below. The code removes the mean of 36 two component snapshots on the fluid nodes of the cropped grid. It checks relative reconstruction errors directly against the omitted sum of squared singular values. The first two modes capture 93.16% of the squared velocity fluctuations in these snapshots. This is an in sample description of a single simulated cycle.

![Two leading modes](modes.png)
