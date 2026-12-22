# DC01 B | Does the plate fit and pass inspection?

H6 clears its intended stud but exceeds the position tolerance by 9.71 µm if the simulated readings are treated as exact. A trial fit would miss the error.

[Study and controls](https://zaibunnisa3058-web.github.io/examples/cold-plate-inspection/) · [Report](inspection.pdf) · [Assembly](DC01_B.FCStd) · [Drawing](../drawing.pdf) · [Complete ZIP](../package.zip)

## What is in the model

This is an independent design and inspection exercise. No physical parts were measured. The nominal 180 × 100 × 12 mm cold plate is revision B of the [server cooling study](https://zaibunnisa3058-web.github.io/projects/rack/). The assembly contains a 9 mm aluminium base and a 3 mm lid. There are six nominal 4 × 3 mm passages and eight nominal Ø5 mm through holes. The lid and base touch with no bond thickness. The plate excludes external fittings, seals, headers, clamps and studs. The stud envelope is a calculation input. No fluid or structural solution is needed for the dimensional comparison.

## Edit and check the assembly

1. Open DC01_B.FCStd in FreeCAD 1.0 or a compatible later version. Save your edits in a copy. The Dimensions variable set drives both parts. The plate sits on A with X from end face C and Y from long face B.
2. Change Lift from 0 to 15 mm to inspect the passages. Return Lift to zero for export. All eight drill locations drive the base and cover together. The visual separation has no manufacturing tolerance.
3. To test the floor and rib, change BaseHeight to 8.96 mm, GrooveDepth to 3.02 mm, GrooveWidth to 4.03 mm, SlotY1 to 15.05 mm and SlotY2 to 28.95 mm. Recompute. The smallest floor is 5.94 mm. The first rib is 9.87 mm.
4. The model has one common groove width and depth. The hydraulic analysis also checks independent branch sizes. The native assembly is nominal and does not incorporate the simulated hole offsets. The drawing and STEP are fixed snapshots. Any dimension change needs a fresh drawing, interference check and analysis.
5. The two [A3 sheets](../drawing.pdf) show the mounting pattern, geometric controls and end section. The [DXF](../profiles.dxf) contains planar profiles in mm. The [STEP](../assembly.step) is the nominal joined pair. The [parts list](../parts.csv) gives quantities, stock and process. These are design review files.

## Reproduce

Unpack the complete archive. Check SHA256SUMS.txt at its root before editing. Start in code/rack/inspection. For the CAD check use the interpreter linked to the installed FreeCAD libraries. On the tested Debian installation it is /usr/bin/python3, FreeCAD 1.0.0, with libraries in /usr/lib/freecad/lib. Set FREECAD_LIB to your own library directory if it differs.

    /usr/bin/python3 native.py

This reopens the native assembly, compares each solid to the reference STEP using cuts in both directions, checks volumes and hole locations, exercises linked dimensions, closes without saving and restores the nominal case. geometry_checks.csv records five checks. Values in edge_at_basic_mm use the basic hole centres. Subtract the radial position allowance for an adverse edge check. For a new build in a disposable copy use the following command. It writes DC01_B.FCStd.

    /usr/bin/python3 native.py --build

For the inspection calculations use Python 3.12, NumPy, Matplotlib, Pillow, DejaVu Sans and FFmpeg with libx264. Keep Python assertions enabled. The renderer also reads the nominal groove centres in ../design.py.

    python -m pip install numpy matplotlib pillow
    python fit.py
    python render.py

fit.py checks the eight [simulated readings](../inspection.csv) against the feature coordinates and limits on sheet 1. No coordinate fitting or random data are introduced. The script writes axes.csv, alignment.csv and metrology.csv. Numeric columns include units. The latter two files hold 121 alignment cases at 1 µm intervals and 11 centre error bounds. The renderer reads these results and geometry_checks.csv. The film shows the offset plane followed by a sweep through independent static cases. At 15 frames per second the guided frames are 30 for H6, 168 for 80 µm and 225 for 100 µm, numbered from zero. Encoded files can vary between systems.

## Interpretation

E = 2 √(ΔX² + ΔY²) is a simplified diametral position error for a parallel straight axis. At the drawing limits g = (5000 − 4520 − 160 − 140) / 2 − d = 90 − d in µm. For each simulated hole substitute its actual diameter and position error. A frame translation d acts once on the full pattern. The independent coordinate check offsets each stud in the adverse radial direction and translates the frame along the H6 error vector. Each H1 to H8 value in alignment.csv uses that same translation. Negative clearance indicates possible interference. Zero clearance means contact. Rotation, surface form, temperature change, locating play and elastic deflection are excluded.

The measurement study assumes a bound u on the length of the centre error vector. The diametral error can change by at most 2u. Values spanning the limit require a new measurement. This is a proposed inspection rule. Actual acceptance needs a measurement plan, full axis evaluation, fixture calibration and an agreed treatment of uncertainty.

See the report for the inspection sequence, material candidate and sources. The convention reference is [ASME Y14.5](https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing). The model and constructed records belong to this portfolio exercise. No supplier test data, certification, production release or third party licence is implied.
