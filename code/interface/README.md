# TI01 • Setting the gap under a cooled electronics lid

[Study and video](https://zaibunnisa3058-web.github.io/projects/interface/) · [Two A3 sheets](drawing.pdf) · [Installed assembly](assembly.step) · [Plan profiles](profiles.dxf)

This design study checks whether a proposed test fixture can keep the thermal pad within its compression limits and the heater below 55 °C. The targets, material properties and fits are assumptions. The study uses no customer drawings, test data or product ratings.

## The decision

A 60 W heater sits on a 124 × 64 mm bed. The cooling lid seats on two 6.80 mm stops. A 1.00 mm pad fills the 0.80 mm nominal gap between the heater and the lid. Can the shop hold the gap across the active area without knowing which pad from the lot will be installed?

With ±0.06 mm on stop height, three of sixteen size and seating combinations miss the proposed compression band of 10% to 30%. At ±0.02 mm, all sixteen stay inside it. The smallest compression is 10.42%. This leaves only 0.42 percentage points at the lower end. Check the assembled gap under load before accepting that design.

The stop height controls the pad thickness. It cannot ensure adequate cooling. At a gap of 0.86 mm and a higher assumed contact resistance, lowering the effective cooling coefficient from 2,500 to 1,500 W/(m² K) raises the predicted heater surface from 53.71 to 56.74 °C. The study uses a 55 °C comparison limit.

## Reproduce

Extract the whole package. Use Python 3.12 in code/interface. Keep assertions enabled.

    python -m pip install numpy scipy matplotlib pillow threadpoolctl reportlab cadquery ezdxf
    python thermal.py
    python plots.py
    python geometry.py
    python drawing.py

For the video use Blender 4.3 and FFmpeg with libx264. Run from code/interface after geometry.py. The helper code/films.py is included. Frames go into render/ and the final movie into media/.

    blender -b -t 4 -P render.py -- 0 80
    python movie.py

The first part separates components for viewing. The thermal sequence scales the 60 W temperature rise by each power fraction. Linearity follows from the constant properties and boundary coefficients. Each frame is an independent steady state. Time in the movie is playback time.

## Drawings and measurement

Sheet 1 locates the holes from datum A on the upper seating face, B on the long side and C at the left end. At maximum material condition the smallest permissible hole is Ø5.20 mm with a Ø0.20 mm position zone. For an ideal straight cylindrical bore the virtual boundary is Ø5.00 mm. A gauge design would also require gauge tolerances. Sheet 2 gives the free pad size and the installed gap, the match between the stops and the flatness and parallelism checks. The ±0.015 mm seating term is a proposed bound on residual gap error after accounting for local component heights. It requires assembly measurements.

The DXF contains six closed plan outlines and four holes in mm. The layer number follows parts.csv. Offsets between DXF views are for drafting. The STEP solids use the assembled coordinates. The STEP pad is 0.80 mm thick with an ideal constant footprint. External clamps, fasteners, cold source, pad bulging and wires are outside the model. geometry.py verifies the reopened solids, volumes, contact pairs, hole centres, DXF units and absence of solid interference. The drawing dimensions describe this revision. A change to geometry requires a new drawing and a review of the simulation.

## Thermal calculation

The active area is the central 36 × 36 mm of the 40 mm square heater. The lid is 100 × 64 × 6 mm with constant conductivity 167 W/(m K). It receives 60 W uniformly over the active area, or 46,296.30 W/m². The rest of the lower face and all side faces are insulated. The upper face exchanges heat with a 30 °C reference fluid through a uniform effective coefficient. No coolant velocity field is solved. Neglect heat flow into the bed and stops. All thermal footprints are centred.

thermal.py solves the cell centred, three dimensional conduction balance. A cosine transform diagonalizes the two lateral difference operators with insulated edges. The through thickness balances are solved by elimination. A half cell resistance connects each outer layer to its face. At 1 mm spacing the code also assembles a sparse physical space matrix and compares the hot face using conjugate gradients. An additional uniform flux test compares against the exact slab solution. The sum of the convective losses must agree with the input.

The pad is a local one dimensional resistance. The installed conductivity is assumed to be 4 W/(m K). The two contacts together contribute 0.000040 m² K/W in the reference case or 0.000100 in a sensitivity case. The heater estimate adds the local pad and contact drops to the hottest lid point. It is a surface temperature. The model excludes semiconductor junction resistance and in plane heat spreading in the heater or pad.

## Files

* corners.csv contains the two stop revisions and 16 combinations per revision. The corner count has no probability interpretation.
* sweep.csv contains 121 gap settings, compression limits and heater predictions. The last column gives the steady power at 55 °C with the lower contact resistance.
* cooling.csv varies the effective heat transfer coefficient. lid.csv changes lid thickness only. Both use the largest B gap of 0.86 mm for the heater.
* mesh.csv tracks cell size, face maxima and heat balance. profile.csv follows the row of cell centres at y = 32.125 mm. faces.zip contains a Tecplot file with 400 × 256 cell centres and both face temperatures on the 0.25 mm grid. The origin is the lid corner, 12 mm from the bed end.
* maps.png and gap.png reproduce the figures in the study.

Measure pad resistance at the intended pressure and temperature. Verify the gap at several locations while the lid is seated. Compare heater, lid and coolant measurements before specifying a pad or clamping load. The dimensions have not been qualified by fabrication or testing.

Background reading includes [ASME Y14.5](https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing), [maximum material condition](https://www.gdandtbasics.com/maximum-material-condition/) and [ASTM D5470](https://store.astm.org/d5470-17r24.html) for thermal transmission measurements. No standard compliance or laboratory test is claimed.
