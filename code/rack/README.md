# DC01 • Machined cold plate for a server cooling loop

[Study and video](https://zaibunnisa3058-web.github.io/projects/rack/) · [Technical report](report.pdf) · [A3 drawings](drawing.pdf) · [STEP assembly](assembly.step) · [DXF profiles](profiles.dxf)

This design study asks how tightly the six channels of a server cold plate need to be machined. The targets are assumed and the inspection readings are simulated. The drawings are for design review. No prototype was built or tested for this example.

## Design decision

The 180 × 100 × 12 mm assembly follows the existing 120 W thermal example. The cover is 3 mm thick. The base is 9 mm thick and has six channels. The slots are dimensioned from a common edge. Eight holes are drilled through the joined pair.

The proposed flow floor is 95 mL/min per passage at 600 mL/min total. Revision B uses a width of 4.00 ±0.03 mm and a depth of 3.00 ±0.02 mm. At equal available pressure, the weakest passage receives 95.40 mL/min. A deficit of about 0.27 Pa at that channel uses up the margin. Measure distribution at the headers before freezing the machining limits.

## A flow setting to test

A 612 mL/min command just clears the two screens when the pressure spread is bounded by 1 Pa, actual total flow is within ±3 mL/min of the command, and viscosity is within ±2% of 0.890 mPa·s. The limiting flow is 95.309 mL/min. The highest straight passage loss is 59.798 Pa in a different configuration. At 615 mL/min the loss can reach 60.086 Pa. At a ±3% viscosity bound no fixed command meets both limits across all permitted configurations. These are imposed scenarios with no assigned probabilities.

Use the third pause in the video to see how the 612 trial sits between the two limits. The green shaded region disappears above a spread of about 1.22 Pa at ±2%. This calculation extends the original 60 Pa balanced pressure target to every straight passage with unequal supply. It excludes the external pressure losses and does not select a pump.

A water column offset of just 0.05 mm corresponds to 0.489 Pa at the assumed density. Correct the pressure reference elevations, quantify the uncertainty and check all six passage flows and losses before changing machining limits. The last page of the report gives a proposed inspection and test sequence.

## Calculation and verification

Let p be the highest passage pressure drop. Each passage has a deficit d between zero and D relative to p. At least one deficit is zero. The steady no slip duct solution gives each flow as C(p − d), so p = (Q + Σ Cd) / Σ C. Here C is expressed in mL/(min·Pa), Q in mL/min and pressures in Pa. All channels have one common length and viscosity per calculation.

Increasing any conductance lowers p because its derivative is −(p − d) / Σ C. For a positive flow, increasing its own conductance increases that flow, whereas increasing a competitor's conductance decreases it. Raising a passage's own deficit reduces its flow and raises the common pressure. These signs determine the adverse combinations. With a fixed pressure spread the flow penalty grows as the common length or viscosity decreases. The pressure maximum instead uses the longest length and highest viscosity.

The report gives the substitution with three reference conductances. At 179.90 mm, a and b refer to the smallest and largest passages. At 180.10 mm, c refers to the smallest passage. For viscosity tolerance fraction f and absolute delivery bound E, the command S must satisfy both inequalities.

    S ≥ 95(1 + 5b/a) + 5bD/(1 − f) + E
    S ≤ 6c(60 − 5D/6)/(1 + f) − E

The lower and upper limits are rounded inward only when selecting integer settings. Compare full precision values for pass decisions. At the 612 trial, Re = 2ρq / [μ(w+h)] is bounded above by 630.29 using the maximum conductance at the low viscosity, 60 Pa, and the smallest sum of sides. Use SI units in this expression. Entrance effects remain untested.

The [velocity solution of Mortensen, Okkels and Bruus](https://arxiv.org/pdf/physics/0412015#page=2), equations 10 and 11, supplies the rectangular duct reference. The single series is compared against an independent expansion of the same Poisson equation on a rectangle. For odd positive m and n the second formulation integrates the two sine factors over the section.

    C = 64wh / (μ L π⁶) × Σ 1 / {m² n² [(m/w)² + (n/h)²]}

This expression returns m³/(s·Pa) with SI inputs. The 801 index single series is a numerical reference. Convergence here concerns truncation of the series. There is no mesh or physical time step. The calculation does not validate real header behaviour.

## Editable assembly and inspection

Use the [FreeCAD assembly](inspection/DC01_B.FCStd) for revision B of the 180 × 100 mm plate. The [inspection study](https://zaibunnisa3058-web.github.io/examples/cold-plate-inspection/) uses the same mounting pattern. At an 80 µm fixture offset the simulated part retains 30.15 µm of radial clearance at H6, yet the hole exceeds its position tolerance by 9.71 µm. The [inspection folder](inspection/README.md) explains how to edit dimensions, check the native solids against the STEP file and repeat the clearance calculation. The flow, machining and mounting studies share this package.

## Where to inspect the grooves before joining

The [drawing review](https://zaibunnisa3058-web.github.io/examples/cold-plate-depth/) connects a gauge reading to the finished opening. A proposed 3 µm reading error bound and a 7 µm change on joining leave 10 µm either side of nominal. These assumptions need a shop trial. See the [report](process/DepthReview.pdf), [process sheets](process/ProcessSheets.pdf), [editable undrilled base and cover](process/BeforeDrilling.FCStd) and [reproduction instructions](process/README.md). The two existing assembly sheets still govern final dimensions. The new model permits separate groove widths and depths.

## Open the engineering files

The A3 sheets show position relative to A, B and C, flatness of the contact face and parallelism of the upper face. Use the explicit limits in the drawing. The STEP file contains two solids in face contact. The six water passages are voids. The geometry is nominal at 20 °C. No allowances for joining distortion, bond layer or cutters are included.

The DXF contains two plan views in mm. The base starts at (0,0) and the lid at (200,0). The GROOVES layer shows pockets, not through cuts. HOLES is a through pattern. The DXF conveys profiles only. Use the drawings for depths, dimensional limits and geometric controls. parts.csv is the parts list.

## Reproduce

In a copy of the rack directory run these commands. Use Python 3.12. The calculation needs NumPy. Geometry needs CadQuery and ezdxf.

    python -m pip install numpy scipy matplotlib pillow reportlab cadquery ezdxf
    python design.py
    python window.py
    python window_plot.py
    python geometry.py
    python plots.py

design.py tests 4,096 section combinations for each tolerance specification. Every channel can independently have its low or high width and depth. Their length is common. The maximum pressure case and the minimum branch case occur at different combinations. The pressure in comparison.csv is evaluated at 180 mm. The script also checks 180.10 mm for the highest passage loss. Each result is based on fully developed rectangular laminar flow. The simplified temperature estimate assigns 20 W to each passage. See [the separate thermal field](https://zaibunnisa3058-web.github.io/projects/thermal/) for conduction.

The DXF and STEP files are regenerated and reopened by geometry.py. The two volumes, eight hole locations per body, six slot floors, bounding dimensions and overlap are checked. inspection.csv contains a constructed example of straight, parallel axes. A coordinate measurement of actual parts requires the complete datum setup and measured surfaces.

The Tecplot archive allocation.zip contains 61 × 61 points. X and Y are width and depth half tolerances in micrometres, not spatial coordinates. The other columns are share in percent, friction loss in Pa and bulk rise in K. header.csv is a separate supply pressure sensitivity calculation. stations.csv gives the mixed temperature profile assuming uniform heat input per length.

## Data for the flow setting study

* window.csv contains 121 pressure spreads for each of five viscosity allowances. It includes the two command limits and the minimum flow and maximum loss for commands of 600, 615 and 612 mL/min. Each row represents a separate steady calculation.
* corners.csv records the extremal results, case counts, mass balance expressed as a volume residual at constant density and bulk energy balance for each test. The heat check recovers the prescribed 20 W per passage by construction. Recreate the individual cases with window.py. Section choices are independent. Pressure patterns have at least one zero deficit. With D = 0 there is only one pattern.
* series.csv lists the largest relative difference from the 801 index reference over the four section corners at both lengths. depth.csv repeats the 1 µm tolerance study at nominal length and exact flow. trial.csv records the 612 trial margins and the water column check.
* window_plot.py renders window.png from window.csv. Open report.pdf for the full calculation. The complete package also contains the CAD scripts, drawing generator, video source and MP4. Verify the unmodified archive contents from the extraction root with `sha256sum -c SHA256SUMS.txt` before running any generators. CAD exports and drawings may contain fresh timestamps when rebuilt.

## Rebuild the drawings and video

In the downloaded package start in code/rack after running geometry.py. Blender 4.3, FFmpeg with libx264 and DejaVu Sans are needed for rendering.

    blender -b -t 4 -P ../assembly.py -- rack 0 80
    cd ..
    python drawings.py rack
    python industry_movies.py rack

The drawing script documents the issued design dimensions. If a design input is edited, review and revise its annotations, calculations and limits together. The exploded view separates the cover for visibility. The next two segments sweep pressure, first with exact flow and then with bounded delivery and viscosity. Playback time does not represent fluid time. At 15 frames per second, zero based frames 104, 144 and 280 show equal supply, a 1 Pa deficit and the 612 trial, respectively.

References include [ASME dimensioning and tolerancing](https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing) and [position with basic dimensions](https://www.gdandtbasics.com/position-tolerance-and-basic-dimensions/). The targets belong to this example.
