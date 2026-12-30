# DC01 B | Lower groove corner radius trial

A 0.40 mm maximum radius leaves a conservative straight passage pressure margin of just 0.097 Pa. Sharper reference sections leave 0.202 Pa. The proposal builds on DC01 B while preserving the existing drawing and inspection studies.

[Study](https://zaibunnisa3058-web.github.io/examples/cold-plate-radius/) | [Parent study](https://zaibunnisa3058-web.github.io/projects/rack/) | [Report](RadiusReport.pdf) | [Review drawing](RadiusReview.pdf) | [FreeCAD](DC01_R.FCStd) | [STEP](DC01_R.step)

This is an independent design exercise. No shop measurements or experimental validation, pressure rating, production approval or client specifications are claimed. The model allows six independently editable groove widths, depths, centre positions and lower corner radii. The two exact arcs in a groove share its radius. The native model is FreeCAD 1.0, not SolidWorks. Export at Lift = 0. The supplemental drawing adds a proposed maximum radius, not a release; original assembly drawing and datum controls govern other features.

## Result and scope

The finished base and cover remain 180 × 100 × 9 and 180 × 100 × 3 mm; six channels are 4.00 ±0.03 × 3.00 ±0.02 mm after joining. Length is 180 ±0.10 mm. The assumed delivered flow is 612 ±3 mL/min, common viscosity 0.890 ±2% mPa·s and pressure spread no greater than 1 Pa. Minimum branch flow 95 mL/min and maximum straight passage pressure loss 60 Pa.

The cross section is steady, uniform and fully developed; no slip at its four walls, including the lower rounded corners. Solve −∇²v = 1 with v = 0 on the boundary. Linear triangular elements on a mapped chordal domain give a conservative lower integral I in mm⁴ by domain inclusion and the variational principle (in exact arithmetic; floating point checks are not certified interval arithmetic). Conductance C = 60e6*I*1e-12/(μ L) in mL/(min·Pa), using μ in Pa·s and L in m.

Positive branch flow makes the weakest branch conductance minimum with a maximum radius and small width/height; the other five at their largest, sharp section maximize competition. The highest loss uses six small maximally rounded channels. At least one imposed deficit is zero; one weak channel sees D in the flow case and five channels see D in the pressure case. The two limits generally occur in different plates.

At R=0.40 mm the conservative bounds are q ≥ 95.166617 mL/min and p ≤ 59.902973 Pa. At R=0.50 mm the pressure screen no longer establishes compliance. This is not proof that a particular physical plate fails. The nominal design uses 0.30 mm. For the proposed maximum of 0.40 mm a demonstrated measurement error bound of 0.02 mm would require a reading ≤0.38 mm. Inspect full length form and establish error before adopting this rule. The earlier depth and mounting studies still apply. Headers, entrance, roughness, joining changes, sealing and thermal response are not calculated here.

The rectangular series reference agrees with the finest sharp FEM integral to 0.00432%. At R=0.40, refining from 160 to 320 target divisions changed I by 0.0118%. Direct mass balance residual across nine radii and both adverse cases is at most 1.14e-13 mL/min. No time step is applicable. Four FreeCAD recomputation/readback cases passed, including separate radii of 0.5 and 0.1 mm. The nominal native/STEP solid difference was zero within the stated volume check tolerance.

## Reproduce
In a disposable copy run:
    sha256sum -c SHA256SUMS.txt
    python -m pip install -r requirements.txt
    python solve.py
    python check.py
    /usr/bin/python3 native.py --build
    python render.py
    python cad_visual.py
    python report.py

FreeCAD must match its Python interpreter and libraries; set FREECAD_LIB if needed. The tested Linux path is /usr/lib/freecad-python3/lib. Rendering needs FFmpeg with libx264 and DejaVu Sans. CAD exports, PDFs and video may have fresh timestamps; compare geometry and numerical data after rerunning. The 15-second clip shows three individual static cases. Pauses at 2.5, 7.5 and 12.5 seconds are at R = 0, 0.40 and 0.50 mm. No physical flow time is represented.

Source: DC01 B parent study, Mortensen et al. 2005 DOI 10.1103/PhysRevE.71.057301, and ASME Y14.5 (2018, R2024) for drawing context. Independent execution by Zaib and a physical trial remain pending.
