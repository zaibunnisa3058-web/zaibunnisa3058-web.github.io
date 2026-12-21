# Heat spreading and model reduction in a liquid cold plate

[Calculation](https://zaibunnisa3058-web.github.io/projects/thermal/) · [Reduced model](https://zaibunnisa3058-web.github.io/projects/heatpod/)

The heat balance and spatial model use the same reference conditions of 120 W and 0.60 L/min of water. Comparing them shows what the bulk outlet temperature can tell us about local heating. This teaching example uses assumed dimensions and properties. It contains no client or university data.

## Reproduction

Use a working copy of this folder with Python 3.12. Commands replace generated results in the working directory. CadQuery is only needed to rebuild the geometry. Keep Python assertions enabled.

    python -m pip install numpy scipy matplotlib
    export OPENBLAS_NUM_THREADS=1
    python audit.py
    python solve.py
    python reduce.py
    python figures.py
    python -m pip install cadquery
    python geometry.py

For a quick coarse grid test, run python solve.py --quick. The full solve creates summary.csv and the two local fields needed to generate the plots and the video. The script audit.py assembles a small coupled sparse system directly and checks it against the separated solve. Both formulations use the same face operators.

## Geometry and inputs

One lane is 180 × 14 × 12 mm. The water passage is 180 × 4 × 3 mm. It begins at y = 5 mm and z = 6 mm. lane.step holds the solid and water as separate bodies in mm. For this thermal idealization the lid and base are a continuous metal. Six repeated pitches cover 84 mm of the 100 mm plate. The model omits the outer margins, holes, headers and end connections.

The repeated pitch receives 20 W over the entire bottom or the strip from x = 72 to 108 mm. All other exterior metal faces are insulated or symmetry planes. Water enters at 25 °C with a fully developed velocity. The code solves the steady conjugate energy equations using constant properties, including three dimensional conduction in the solid and cross section diffusion in the fluid. It omits axial fluid conduction, viscous heating and thermal contact resistance.

Each half pitch uses zero normal heat flux at the two y boundaries. The velocity is integrated over each cell using a double sine expansion. A separate single series checks conductance. At each interface face, two half cells give a shared conductance. The upwind enthalpy flux uses the upstream fluid cell. In the metal a cosine transform decouples the axial conduction operator. Sparse factorizations and a GMRES interface solve retain the full coupled balance. See solve.py for residual thresholds.

## Output

* summary.csv contains 20 runs. The three refinement levels at the reference flow differ from the separate flow sweep with 360 axial cells and 48 vertical cells. Names uniform and pad mean full length and central strip.
* stations.csv gives base peaks at cell centres and flow weighted temperatures at outgoing faces. lane.zip stores one base and five sections in Tecplot ASCII. Coordinates are mm and values are °C. The water flag is one in the passage.
* reduce.py samples 13 flows on the middle mesh. Seven temperature fields train the basis and six intermediate cases test it. In thermal_pod.csv rank 0 means linear interpolation, rank −1 is direct cubic interpolation, and positive ranks use cubic interpolation of the POD coefficients.
* reduced.npz contains the training flows, basis rows, coefficients and mean. Reconstruct with PchipInterpolator(flows, coeff, axis=0)(q) @ basis + mean and reshape to (180,56). Values are °C. Limit q to 0.30 through 1.20 L/min. validation.npz is used for the comparison movie.

The peak temperature changes by 0.1045 K for the strip on the last grid refinement. The reduced model is evaluated against its own middle mesh, so its errors do not establish accuracy against measurements.
